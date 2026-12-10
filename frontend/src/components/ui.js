import React from 'react';
import { GuestShell } from './Invitation.js';
import { api, modes } from '../services/api.js';
export const h = React.createElement;
export const F = React.Fragment || 'div';
export const el = (tag, props, ...children) => h(tag, props, ...children.flat(Infinity).filter(x => x !== null && x !== undefined && x !== false));
export const div = (cls, ...children) => el('div', { className: cls }, children);
export const title = (s) => el('h2', null, s);
export const card = (...children) => el('section', { className: 'card' }, children);
export const button = (s, onClick, props = {}) => el('button', { type: 'button', onClick, ...props }, s);
export const submitButton = (s, props = {}) => el('button', { type: 'submit', ...props }, s);
export const link = (url, s, props = {}) => el('a', { href: url, ...props }, s);
export const field = (label, control) => el('label', null, label, control);
export const input = (name, props = {}) => el('input', { name, ...props });
export const textarea = (name, props = {}) => el('textarea', { name, ...props });
export const select = (name, options, props = {}) => el('select', { name, ...props }, options.map(o => Array.isArray(o) ? el('option', { key: o[0], value: o[0] }, o[1]) : el('option', { key: o, value: o }, o)));
export const check = (name, label, props = {}) => el('label', { className: 'check' }, input(name, { type: 'checkbox', ...props }), label);
export const row = (...children) => div('row', children);
export const image = (src, props = {}) => el('img', { src, alt: 'Wedding photograph', className: 'preview', ...props });
export const form = (fn, ...children) => el('form', { onSubmit: fn }, children);
export const modeOptions = Object.entries(modes);
export const demo = b => b.demo && el('span', { className: 'demo-label' }, 'REHEARSAL · SAMPLE CONTENT');
export function Backdrop({ b }) { return el('div', { className: 'wedding-backdrop', 'aria-hidden': 'true', style: { '--portrait-opacity': (b.background_opacity ?? 18) / 100, '--portrait-position': b.background_position || 'center center' } }, el('div', { className: 'wedding-photo', style: { backgroundImage: `url("/api/wedding/background?v=${encodeURIComponent(b.background_revision || 0)}")` } }), div('wedding-shade'), div('wedding-frame')); }
export function Shell({ b, role, children, notify, path }) {
    if (path && !path.startsWith('/admin') && path !== '/display')
        return h(GuestShell, { b, path }, children);
    const nav = role ? [[['admin', 'operator'].includes(role), '/admin/show', 'Show Desk'], [['admin', 'operator'].includes(role), '/admin/control', 'Control'], [['admin', 'moderator'].includes(role), '/admin/moderation', 'Moderation'], [['admin', 'judge1', 'judge2', 'judge3'].includes(role), '/admin/judging', 'Judging'], [role === 'admin', '/admin/content', 'Content'], [['admin', 'operator', 'display'].includes(role), '/display', 'LED']].filter(x => x[0]).map(x => link(x[1], x[2], { key: x[1] })) : []; return el(F, null, h(Backdrop, { b }), el('main', { className: 'shell ' + (role ? 'staff-shell' : 'guest') }, el('header', { className: 'nav' }, link('/', b.name, { className: 'brand' }), role ? el('nav', { className: 'row' }, nav, button('Sign out', async () => { try {
    await api('/api/admin/logout', 'POST');
    location.href = '/admin/login';
}
catch (e) {
    notify(e.message);
} }, { className: 'secondary' })) : link('/', 'Home')), demo(b), children, el('footer', null, `${b.name} · ${b.date} · Technology Department`))); }
export class Page extends React.Component {
    constructor(p) { super(p); this.state = { busy: false, error: '', data: null }; this.alive = false; this.running = false; }
    componentDidMount() { this.alive = true; }
    componentWillUnmount() { this.alive = false; clearInterval(this.interval); clearInterval(this.clock); }
    safe(s) { if (this.alive)
        this.setState(s); }
    async run(fn) { if (this.running)
        return; this.running = true; this.safe({ busy: true, error: '' }); try {
        await fn();
    }
    catch (e) {
        this.safe({ error: e.message });
        this.props.notify?.(e.message);
    }
    finally {
        this.running = false;
        this.safe({ busy: false });
    } }
    handler(fn) { return e => { e.preventDefault(); const f = new FormData(e.currentTarget); const target = e.currentTarget; this.run(() => fn(f, target)); }; }
    action(fn) { return () => this.run(fn); }
    async load(url) { try {
        const data = await api(url);
        this.safe({ data, error: '' });
        return data;
    }
    catch (e) {
        this.safe({ error: e.message });
        return null;
    } }
    startPoll(fn, ms) { let pending = false; const tick = async () => { if (pending || this.running || !this.alive)
        return; pending = true; try {
        await fn();
    }
    catch (e) {
        this.safe({ error: e.message });
    }
    finally {
        pending = false;
    } }; tick(); this.interval = setInterval(tick, ms); }
    wrap(...content) { return h(Shell, { ...this.props }, this.state.error && div('notice', this.state.error), el('fieldset', { disabled: this.state.busy, className: 'page-fields' }, content)); }
    async change(url, method = 'POST', body) { await api(url, method, body); await this.reload?.(); }
}
export function Ranking({ rows = [] }) { return div('tablewrap', el('table', null, el('thead', null, el('tr', null, ['Rank', 'Table', 'Points'].map(x => el('th', { key: x }, x)))), el('tbody', null, rows.length ? rows.map(r => el('tr', { key: r.label }, el('td', null, r.rank), el('td', null, r.label), el('td', null, r.score))) : el('tr', null, el('td', { colSpan: 3 }, 'No participating tables yet'))))); }
export function Progress({ s, b }) { return div('mosaic-progress', div('progress-label', el('span', null, `${s.photo_count || 0} approved contributions`), el('span', null, `Goal ${b.photo_goal}`)), div('bar', el('span', { style: { width: Math.min(100, (s.photo_count || 0) / b.photo_goal * 100) + '%' } }))); }

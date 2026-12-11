import React from 'react';
import { h, el, div, button, image, demo, Backdrop, Progress, Page } from '../components/ui.js';
import { Question } from '../components/Question.js';
import { api } from '../services/api.js';
const welcomePlaceholders = ['rings', 'hands'];

function welcomeSlides(photoIds) {
    return ['couple', ...(photoIds.length ? photoIds : welcomePlaceholders)];
}

class WelcomeScreen extends React.Component {
    state = { photos: [], current: 'couple', previous: null };
    componentDidMount() {
        this.active = true;
        this.refreshPhotos();
        this.refreshTimer = setInterval(() => this.refreshPhotos(), 15000);
        this.slideTimer = setInterval(() => this.setState(({ photos, current }) => {
            const slides = welcomeSlides(photos);
            return { previous: current, current: slides[(slides.indexOf(current) + 1) % slides.length] };
        }), 10000);
    }
    componentWillUnmount() {
        this.active = false;
        clearInterval(this.refreshTimer);
        clearInterval(this.slideTimer);
    }
    async refreshPhotos() {
        if (this.fetching) return;
        this.fetching = true;
        try {
            const rows = await api('/api/photos/public');
            if (this.active) {
                const photos = rows.map(row => row.id);
                const slides = welcomeSlides(photos);
                this.setState(({ current, previous }) => ({
                    photos, current: slides.includes(current) ? current : 'couple',
                    previous: slides.includes(previous) ? previous : null
                }));
            }
        } catch {
            // The screen can continue its rotation during a connection interruption.
        } finally { this.fetching = false; }
    }
    renderSlide(id, current) {
        const b = this.props.b;
        const url = typeof id === 'number' ? '/api/photos/' + id + '/image'
            : id === 'couple' && b.background_revision ? '/api/wedding/background?v=' + b.background_revision : null;
        const type = typeof id === 'number' ? 'upload' : id;
        return el('div', {
            key: id, className: 'led-slide led-' + type + (current ? ' is-current' : ''),
            'aria-hidden': true, style: url ? { '--led-image': 'url("' + url + '")' } : undefined
        });
    }
    render() {
        const { previous, current } = this.state;
        return el('section', { className: 'led-welcome' },
            previous != null && this.renderSlide(previous, false),
            this.renderSlide(current, true), el('h1', null, 'KAREZ'));
    }
}

export class Display extends Page {
    constructor(p) { super(p); this.state = { ...this.state, last: 0, offset: 0, extras: [], hidden: false, sound: false }; this.cue = ''; }
    componentDidMount() { super.componentDidMount(); this.startPoll(() => this.reload(), 900); this.clock = setInterval(() => this.safe({ tick: Date.now() }), 500); this.keys = e => { if (e.repeat || e.ctrlKey || e.altKey || e.metaKey || /INPUT|TEXTAREA|SELECT/.test(e.target.tagName))
        return; const k = e.key.toLowerCase(); if (k === 'f')
        this.fullscreen(); if (k === 'm')
        this.toggleSound(); if (k === 'h')
        this.setState(s => ({ hidden: !s.hidden })); }; document.addEventListener('keydown', this.keys); }
    componentWillUnmount() { super.componentWillUnmount(); document.removeEventListener('keydown', this.keys); this.audio?.close(); }
    async fullscreen() { try {
        if (document.fullscreenElement)
            await document.exitFullscreen();
        else
            await document.documentElement.requestFullscreen();
    }
    catch {
        this.props.notify('Use browser fullscreen (F11)');
    } }
    async toggleSound() { try {
        if (!this.audio)
            this.audio = new (window.AudioContext || window.webkitAudioContext)();
        if (this.state.sound) {
            await this.audio.suspend();
            this.safe({ sound: false });
        }
        else {
            await this.audio.resume();
            this.safe({ sound: this.audio.state === 'running' });
        }
    }
    catch (e) {
        this.props.notify(e.message);
    } }
    chime(type) { if (!this.state.sound || this.audio?.state !== 'running')
        return; const notes = type === 'open' ? [440, 660] : type === 'revealed' ? [523, 659, 784] : type === 'draw' ? [392, 523, 659, 784] : [330]; notes.forEach((n, i) => { const o = this.audio.createOscillator(), g = this.audio.createGain(), t = this.audio.currentTime + i * .13; o.type = 'sine'; o.frequency.value = n; g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(.09, t + .025); g.gain.exponentialRampToValueAtTime(.001, t + .25); o.connect(g).connect(this.audio.destination); o.start(t); o.stop(t + .26); }); }
    async reload() { const s = await api('/api/event/state'), q = s.question, mode = s.mode; let extras = []; if (mode === 'leaderboard')
        extras = await api('/api/quiz/leaderboard'); if (mode === 'blessings')
        extras = await api('/api/blessings/public'); if (mode === 'photos' && !s.photo_award)
        extras = await api('/api/photos/public'); const cue = ['quiz', 'poll'].includes(mode) ? `${mode}:${q?.id}:${q?.phase}` : mode === 'draw' ? `${mode}:${s.draw?.id}` : mode; if (this.cue && this.cue !== 'blank' && this.cue !== cue) {
        if (['quiz', 'poll'].includes(mode) && q && ['open', 'locked', 'revealed'].includes(q.phase))
            this.chime(q.phase);
        if (mode === 'draw' && s.draw)
            this.chime('draw');
    } this.cue = cue; this.safe({ data: s, extras, last: Date.now(), offset: s.server_time - Date.now() / 1000, error: '' }); }
    render() { const s = this.state.data || {}, b = this.props.b, mode = s.mode || 'blank', a = this.state.extras, q = s.question, index = a.length ? Math.floor(Date.now() / 10000) % a.length : 0; let content; if (mode === 'blank')
        content = null;
    else if (['quiz', 'poll'].includes(mode))
        content = h(Question, { key: q?.id || 0, q: q?.kind === mode ? q : null, b, offset: this.state.offset, led: true });
    else if (mode === 'leaderboard')
        content = el('div', null, div('eyebrow', 'The Royal Arena'), el('h1', null, 'Leaderboard'), a.length ? div('stage-podium', a.slice(0, 3).map((r, i) => el('article', { key: r.label, className: `podium podium-${i + 1}` }, el('span', { className: 'podium-rank' }, `${r.rank === 1 ? '♛ ' : ''}#${r.rank}`), el('h2', null, r.label), el('strong', null, r.score), el('span', null, 'POINTS')))) : el('h2', null, 'Awaiting the first results'), div('stage-rank-list', a.slice(3, 5).map(r => el('div', { key: r.label }, el('span', null, `#${r.rank} · ${r.label}`), el('strong', null, r.score)))));
    else if (mode === 'blessings') {
        const v = a[index];
        content = el('div', null, div('eyebrow', 'The Royal Blessing Wall'), v ? el('div', null, el('p', { className: 'screen-message' }, `“${v.message}”`), el('h2', null, `— ${v.name || 'Anonymous'}`)) : el('div', null, el('h1', null, 'Words of Love & Blessings'), el('h2', null, 'Scan the KAREZ code to participate')));
    }
    else if (mode === 'draw')
        content = el('div', { key: s.draw?.id || 0 }, div('eyebrow', 'Royal Fortune Wheel'), s.draw && div('fortune-disc', el('span', null, '✦')), div('wheel-number ' + (s.draw ? 'reveal-winner' : ''), s.draw?.label || 'Ready'), el('h2', null, s.draw?.prize || 'Awaiting the next draw'));
    else if (mode === 'video')
        content = el('div', null, div('eyebrow', 'A Story Written by Grace'), s.film_ready ? el('div', null, el('video', { src: '/api/video', controls: true, playsInline: true, preload: 'metadata' }), el('p', null, 'Press play when cued by the MC.')) : el('h1', null, 'Film awaiting replacement'));
    else if (mode === 'photos') {
        const v = s.photo_award || a[index];
        content = el('div', null, div('eyebrow', s.photo_award ? 'Royal Portrait Challenge · Award presentation' : 'Royal Portrait Challenge'), v ? el('div', null, image(`/api/photos/${v.id}/image`, { alt: 'Approved guest photo' }), el('h2', null, `${v.label || 'Guest contribution'} · ${v.category || 'Wedding memories'}`)) : el('h1', null, 'Capture the Joy'));
    }
    else if (mode === 'mosaic')
        content = el('div', null, div('eyebrow', 'One Love, Many Faces'), s.mosaic ? image(`/api/mosaic/${s.mosaic.id}/image`, { className: 'mosaic-full', alt: 'Wedding mosaic' }) : el('h1', null, 'Our collective portrait is taking shape'), h(Progress, { s, b }));
    else
        content = h(WelcomeScreen, { b });
    const welcome = mode === 'welcome';
    return el(React.Fragment || 'div', null, mode !== 'blank' && !welcome && h(Backdrop, { b }), el('main', { className: `display stage-${mode} ${mode === 'blank' ? 'blank' : ''}` }, mode !== 'blank' && !welcome && demo(b), content), el('div', { id: 'stage-tools', className: 'stage-tools', hidden: mode === 'blank' || this.state.hidden }, button('Fullscreen (F)', () => this.fullscreen()), button(`Sound ${this.state.sound ? 'on' : 'off'} (M)`, () => this.toggleSound()), button('Hide (H)', () => this.setState({ hidden: true }))), (this.state.error || Date.now() - this.state.last > 5000) && mode !== 'blank' && div('stage-connection', 'Signal interrupted · waiting for event server')); }
}

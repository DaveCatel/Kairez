import React from 'react';
import { h, el, div, Shell } from './components/ui.js';
import { api } from './services/api.js';
import { Home, Help } from './pages/guest/Home.js';
import { Game } from './pages/guest/Game.js';
import { Blessings } from './pages/guest/Blessings.js';
import { Photos } from './pages/guest/Photos.js';
import { Mosaic } from './pages/guest/Mosaic.js';
import { Info } from './pages/guest/Info.js';
import { Leaderboard } from './pages/guest/Leaderboard.js';
import { Login } from './pages/staff/Login.js';
import { Moderation } from './pages/staff/Moderation.js';
import { Judging } from './pages/staff/Judging.js';
import { Content } from './pages/staff/Content.js';
import { ShowDesk } from './pages/control/ShowDesk.js';
import { Control } from './pages/control/Control.js';
import { Display } from './pages/Display.js';
const routes = { '/': Home, '/help': Help, '/play': Game, '/vote': Game, '/blessings': Blessings, '/photos': Photos, '/mosaic': Mosaic, '/fortune': Info, '/story': Info, '/leaderboard': Leaderboard, '/admin/login': Login, '/admin/show': ShowDesk, '/admin/control': Control, '/admin/content': Content, '/admin/moderation': Moderation, '/admin/judging': Judging, '/display': Display };
const allowed = { '/admin/show': ['admin', 'operator'], '/admin/control': ['admin', 'operator'], '/admin/content': ['admin'], '/admin/moderation': ['admin', 'moderator'], '/admin/judging': ['admin', 'judge1', 'judge2', 'judge3'], '/display': ['admin', 'operator', 'display'] };
export default class App extends React.Component {
    constructor(p) { super(p); this.state = { b: null, role: null, ready: false, error: '', notice: '' }; this.path = location.pathname.replace(/\/$/, '') || '/'; }
    async componentDidMount() { try {
        const b = await api('/api/wedding');
        this.setBrand(b);
        let role = null;
        if (allowed[this.path]) {
            try {
                role = (await api('/api/admin/me')).role;
            }
            catch {
                location.href = '/admin/login';
                return;
            }
            if (!allowed[this.path].includes(role))
                throw Error('This staff role cannot access this page.');
        }
        else if (this.path !== '/admin/login')
            await api('/api/guest/session', 'POST');
        this.setState({ role, ready: true });
        this.brandTimer = setInterval(async () => { try {
            const next = await api('/api/wedding');
            if (JSON.stringify(next) !== JSON.stringify(this.state.b))
                this.setBrand(next);
        }
        catch { } }, 15000);
    }
    catch (e) {
        this.setState({ error: e.message });
    } }
    componentWillUnmount() { clearInterval(this.brandTimer); clearTimeout(this.toastTimer); }
    componentDidCatch(error) { this.setState({ error: error.message }); }
    setBrand = b => { document.title = `${b.name} — ${b.subtitle}`; this.setState({ b }); };
    notify = notice => { this.setState({ notice }); clearTimeout(this.toastTimer); this.toastTimer = setTimeout(() => this.setState({ notice: '' }), 4500); };
    render() { const { b, role, ready, error, notice } = this.state, Component = routes[this.path]; const startClass = this.path.startsWith('/admin') || this.path === '/display' ? 'shell' : 'shell guest-start'; if (error)
        return div(startClass, el('h1', null, 'KAREZ'), div('notice', error), el('a', { href: '/admin/login' }, 'Staff sign-in'), el('p', null, el('a', { href: '/' }, 'Return home')), el('button', {onClick:()=>location.reload()}, 'Retry connection')); if (!ready)
        return el('main', { className: 'page-skeleton', role: 'status', 'aria-label': 'Loading page', 'aria-busy': true }); return el(React.Fragment || 'div', null, Component ? h(Component, { b, role, path: this.path, notify: this.notify, setBrand: this.setBrand }) : h(Shell, { b, role, notify: this.notify }, el('h1', null, 'Page not found')), notice && el('div', { className: 'status-note', role: 'status', 'aria-live': 'polite' }, notice)); }
}

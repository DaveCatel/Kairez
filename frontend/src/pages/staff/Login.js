import { el, card, field, input, select, form, submitButton, Page } from '../../components/ui.js';
import { api } from '../../services/api.js';
export class Login extends Page {
    render() { return this.wrap(el('h1', null, 'Staff sign-in'), card(form(this.handler(async (f) => { const r = await api('/api/admin/login', 'POST', Object.fromEntries(f)); location.href = r.role === 'display' ? '/display' : r.role === 'moderator' ? '/admin/moderation' : r.role.startsWith('judge') ? '/admin/judging' : '/admin/show'; }), field('Role', select('role', ['admin', 'operator', 'moderator', 'judge1', 'judge2', 'judge3', 'display'])), field('Password', input('password', { type: 'password', required: true, autoComplete: 'current-password' })), submitButton('Sign in')))); }
}

import { el, card, field, input, textarea, select, form, submitButton } from '../../components/ui.js';
import { Question } from '../../components/Question.js';
import { api } from '../../services/api.js';
import { LivePage } from './LivePage.js';
export class Blessings extends LivePage {
    constructor(p) { super(p); this.state = { ...this.state, length: 0 }; }
    render() { return this.wrap(el('h1', null, 'Royal Blessing Wall'), el('p', { className: 'muted' }, 'Your words. Their lifelong memories.'), card(form(this.handler(async (f, t) => { await api('/api/blessings', 'POST', Object.fromEntries(f)); t.reset(); this.safe({ length: 0 }); this.props.notify('Blessing received. Awaiting moderation.'); }), field('Name (optional)', input('name', { maxLength: 80 })), field('Category', select('category', ['Prayer', 'Scripture', 'Marriage advice', 'Congratulations'])), field('Message', textarea('message', { required: true, maxLength: 240, rows: 5, onChange: e => this.setState({ length: e.target.value.length }) })), el('p', { className: 'muted' }, `${this.state.length} / 240 characters`), field('Who may see this?', select('visibility', [['private', 'Private — couple and authorized staff'], ['public', 'Public — approved LED display and keepsake']])), submitButton(this.state.data?.blessing_open === false ? 'Submissions closed' : 'Send blessing', { disabled: !this.state.data?.blessing_open || !this.fresh() })))); }
}

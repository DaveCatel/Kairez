import { el, div } from '../../components/ui.js';
import { floral } from '../../components/Invitation.js';
import { api } from '../../services/api.js';
import { LivePage } from './LivePage.js';
export class Info extends LivePage {
    render() { const draw = this.props.path === '/fortune', s = this.state.data || {}; return this.wrap(el('section', { className: 'guest-info' }, el('h1', null, draw ? 'Royal Fortune Wheel' : 'A Story Written by Grace'), floral('divider', 'divider'), el('p', null, draw ? (s.draw ? `Latest winner: ${s.draw.label} · ${s.draw.prize}` : 'Watch the LED screen for the next prize draw.') : 'A special film celebrating the couple’s journey. Watch the premiere on the main LED screen.'))); }
}

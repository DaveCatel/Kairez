import { el, div } from '../../components/ui.js';
import { Question } from '../../components/Question.js';
import { api } from '../../services/api.js';
import { LivePage } from './LivePage.js';
export class Info extends LivePage {
    render() { const draw = this.props.path === '/fortune', s = this.state.data || {}; return this.wrap(el('section', { className: 'hero' }, div('crest', draw ? '✺' : '▷'), el('h1', null, draw ? 'Royal Fortune Wheel' : 'A Story Written by Grace'), el('p', null, draw ? (s.draw ? `Latest winner: ${s.draw.label} · ${s.draw.prize}` : 'Watch the LED screen for the next prize draw.') : 'A special film celebrating the couple’s journey. Watch the premiere on the main LED screen.'))); }
}

import { h, el, card, link, button, image, Progress } from '../../components/ui.js';
import { Question } from '../../components/Question.js';
import { api } from '../../services/api.js';
import { LivePage } from './LivePage.js';
export class Mosaic extends LivePage {
    render() { const s = this.state.data || {}; return this.wrap(el('h1', null, 'One Love, Many Faces'), card(h(Progress, { s, b: this.props.b }), s.mosaic ? image(`/api/mosaic/${s.mosaic.id}/image`, { alt: 'Published wedding mosaic' }) : el('p', null, 'The final portrait will be unveiled during the reception.'), link('/photos', 'Contribute a photo', { className: 'button' }))); }
}

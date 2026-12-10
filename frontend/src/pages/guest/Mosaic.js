import { h, el, card, link, button, image, Progress } from '../../components/ui.js';
import { floral } from '../../components/Invitation.js';
import { api } from '../../services/api.js';
import { LivePage } from './LivePage.js';
export class Mosaic extends LivePage {
    render() { const s = this.state.data || {}; return this.wrap(el('h1', null, 'One Love, Many Faces'), floral('divider', 'divider'), card(h(Progress, { s, b: this.props.b }), s.mosaic ? image(`/api/mosaic/${s.mosaic.id}/image`, { alt: 'Published wedding mosaic' }) : el('p', null, 'The final portrait will be unveiled during the reception.'), link('/photos', 'Contribute a photo', { className: 'button' }))); }
}

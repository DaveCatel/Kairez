import { el, card, field, input, select, check, form, submitButton, image } from '../../components/ui.js';
import { floral } from '../../components/Invitation.js';
import { api, categories, compressPhoto } from '../../services/api.js';
import { LivePage } from './LivePage.js';
export class Photos extends LivePage {
    componentWillUnmount() { super.componentWillUnmount(); if (this.preview)
        URL.revokeObjectURL(this.preview); }
    render() { return this.wrap(el('h1', null, 'Royal Portrait Challenge'), floral('divider', 'divider'), el('p', null, 'Capture a moment of joy or contribute to One Love, Many Faces.'), card(form(this.handler(async (f, t) => { const blob = await compressPhoto(f.get('file')); f.set('file', blob, 'guest-photo.jpg'); for (const k of ['consent', 'display_ok', 'mosaic_ok'])
        f.set(k, f.has(k) ? 'true' : 'false'); await api('/api/photos', 'POST', f); t.reset(); if (this.preview)
        URL.revokeObjectURL(this.preview); this.preview = null; this.safe({ preview: null }); this.props.notify('Photo received. Awaiting moderation.'); }), field('Photo (JPEG, PNG, WebP)', input('file', { type: 'file', accept: 'image/jpeg,image/png,image/webp', required: true, onChange: e => { if (this.preview)
            URL.revokeObjectURL(this.preview); this.preview = e.target.files[0] ? URL.createObjectURL(e.target.files[0]) : null; this.setState({ preview: this.preview }); } })), this.state.preview && image(this.state.preview, { alt: 'Selected photo' }), field('Category', select('category', [['', 'Mosaic / general contribution'], ...categories])), el('p', { className: 'muted' }, 'Challenge entries require a table captain and public display consent.'), check('consent', 'Everyone pictured agrees to the intended use.', { required: true }), check('display_ok', 'Allow approved LED display and challenge use.'), check('mosaic_ok', 'Allow inclusion in the mosaic and keepsake.'), submitButton(this.state.data?.photo_open === false ? 'Submissions closed' : 'Upload photo', { disabled: !this.state.data?.photo_open || !this.fresh() }))), el('p', { className: 'muted' }, 'Photos are moderated. Contact event staff to withdraw a submission.')); }
}

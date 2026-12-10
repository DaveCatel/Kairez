import { el, div, field, input, textarea, select, form, submitButton } from '../../components/ui.js';
import { floral } from '../../components/Invitation.js';
import { api } from '../../services/api.js';
import { LivePage } from './LivePage.js';

export class Blessings extends LivePage {
    constructor(p) {
        super(p);
        this.state = { ...this.state, length: 0, visibility: 'private', sealed: false };
    }
    render() {
        const { visibility, sealed, length, data } = this.state;
        return this.wrap(div('eyebrow', 'No code needed'), el('h1', null, 'Leave a Wish'), floral('divider', 'divider'),
            sealed && el('p', { className: 'receipt', role: 'status' }, 'Your wish has been sealed. Thank you.', floral('corner', 'sprig')),
            form(this.handler(async (fields, target) => {
                await api('/api/blessings', 'POST', Object.fromEntries(fields));
                target.reset();
                this.safe({ length: 0, visibility: 'private', sealed: true });
            }),
            field('Name (optional)', input('name', { maxLength: 80 })),
            field('Category', select('category', ['Prayer', 'Scripture', 'Marriage advice', 'Congratulations'])),
            field('Message', textarea('message', { required: true, maxLength: 240, rows: 5,
                onChange: e => this.setState({ length: e.target.value.length, sealed: false }) })),
            el('p', { className: 'muted' }, length + ' / 240 characters'),
            el('fieldset', { className: 'segments' }, el('legend', null, 'Who may see this?'),
                ['public', 'private'].map(value => el('label', { key: value },
                    input('visibility', { type: 'radio', value, checked: visibility === value,
                        onChange: () => this.setState({ visibility: value }), 'aria-describedby': 'visibility-help' }),
                    el('span', null, value === 'public' ? 'Public' : 'Private')))),
            el('p', { id: 'visibility-help', className: 'muted' }, visibility === 'public'
                ? 'Approved wishes may appear on the big screen and in the guest book.'
                : 'Seen by the couple and authorized staff.'),
            submitButton(data?.blessing_open === false ? 'Submissions closed' : 'Seal my wish',
                { disabled: !data?.blessing_open || !this.fresh() })));
    }
}

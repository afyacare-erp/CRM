from odoo import _, fields, models
from odoo.exceptions import UserError


class StockPicking(models.Model):
    _inherit = "stock.picking"

    approval_status = fields.Selection(
        [
            ('draft', 'Draft'),
            ('pending', 'Pending'),
            ('approved', 'Approved'),
            ('rejected', 'Rejected'),
        ],
        string='Approval Status',
        default='draft',
    )
    approved_by = fields.Many2one("res.users", string="Approved By")
    is_created_by_user = fields.Boolean(
        string='Is Created by User',
        compute='_compute_is_created_by_user',
    )
    is_user_in_approvedby = fields.Boolean(
        string='Is User in Approved By',
        compute='_compute_is_user_in_approvedby',
    )
    approved_time = fields.Datetime(string='Approved On')

    def _compute_is_created_by_user(self):
        current_user = self.env.user
        for rec in self:
            rec.is_created_by_user = current_user == rec.create_uid

    def _compute_is_user_in_approvedby(self):
        current_user = self.env.user
        for rec in self:
            rec.is_user_in_approvedby = current_user == rec.approved_by

    def send_for_approval(self):
        mail_template = self.env.ref('afya_care.afyacare_transfer_approval_template', raise_if_not_found=False)
        for rec in self:
            rec.approval_status = 'pending'
            if rec.user_id.partner_id and rec.user_id.partner_id.supervisor:
                rec.approved_by = rec.user_id.partner_id.supervisor
                if mail_template:
                    mail_template.sudo().write({'email_to': rec.approved_by.partner_id.email})
                    mail_template.send_mail(rec.id, force_send=True)
                    rec.message_post(
                        body=_("Approval request has been sent to %s.", rec.approved_by.name)
                    )
            else:
                raise UserError(_('Cannot find partner or supervisor.'))

    def button_approve(self):
        mail_template = self.env.ref('afya_care.afyacare_transfer_approve_reject_template', raise_if_not_found=False)
        for rec in self:
            rec.approval_status = 'approved'
            rec.message_post(
                body=_("Transfer has been approved by %s.", rec.approved_by.name)
            )
            rec.approved_time = fields.Datetime.now()
            if mail_template:
                mail_template.sudo().write({'email_to': rec.user_id.partner_id.email})
                mail_template.send_mail(rec.id, force_send=True)

    def button_reject(self):
        mail_template = self.env.ref('afya_care.afyacare_transfer_approve_reject_template', raise_if_not_found=False)
        for rec in self:
            rec.approval_status = 'rejected'
            rec.message_post(
                body=_("Transfer has been rejected by %s.", rec.approved_by.name)
            )
            if mail_template:
                mail_template.sudo().write({'email_to': rec.user_id.partner_id.email})
                mail_template.send_mail(rec.id, force_send=True)

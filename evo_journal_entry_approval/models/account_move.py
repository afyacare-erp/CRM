# -*- coding: utf-8 -*-
from datetime import date
from markupsafe import Markup
from odoo import api, fields, models


class AccountMove(models.Model):
    _inherit = 'account.move'

    @api.model_create_multi
    def create(self, vals_list):
        res = super(AccountMove, self).create(vals_list)
        res.write({
            'waiting_state': 'draft',
        })
        return res

    waiting_state = fields.Selection(
        [('draft', 'Draft'), ('waiting_for_approval', 'Waiting for Approval'), ('done', 'Done'), ('cancel', 'Cancelled')], default="draft",
        string='Waiting State')
    approval_hide = fields.Boolean(compute='compute_approval', string='Approval Hide', store=True)
    approved_by = fields.Many2one('res.users', string='Approved By')
    approved_date = fields.Date(string='Approved Date')

    @api.depends('journal_id')
    def compute_approval(self):
        for rec in self:
            if rec.journal_id.verification_required == True:
                rec.approval_hide = True
            else:
                rec.approval_hide = False

    def action_submit_for_approval(self):
        for rec in self:
            if rec.journal_id.verification_required == True:
                rec.write({'waiting_state': 'waiting_for_approval'})

    def action_approval(self):
        for rec in self:
            rec.waiting_state = 'done'
            rec.write({'approved_by': rec.env.user and rec.env.user.id or False, 'approved_date': date.today()})
            display_msg = Markup(
                f"Approved By : {rec.env.user.name}<br/>Approved Date : {date.today()}"
            )
            rec.message_post(body=display_msg)
            rec.action_post()

    def button_draft(self):
        self.waiting_state = 'draft'
        return super(AccountMove, self).button_draft()

    def button_cancel(self):
        self.waiting_state = 'cancel'
        return super(AccountMove, self).button_cancel()

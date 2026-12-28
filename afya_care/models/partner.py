from odoo import fields, models


class ResPartner(models.Model):
    _inherit = "res.partner"

    supervisor = fields.Many2one("res.users", string="Supervisor")

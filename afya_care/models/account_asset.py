from dateutil.relativedelta import relativedelta

from odoo import api, fields, models


class AccountAsset(models.Model):
    _inherit = 'account.asset'

    location_id = fields.Many2one('afyacare.location', string="Location")
    asset_tag_id = fields.Many2one('afyacare.asset.tag', string="Asset Tag")
    asset_condition_id = fields.Many2one('afyacare.asset.condition', string="Asset Condition")
    asset_user_id = fields.Many2one('afyacare.asset.user', string="Asset User")
    serial_number_id = fields.Many2one('afyacare.serial.number', string="Serial Number")
    afy_salvage_value = fields.Float(string="Salvage Value")
    afy_remaining_active_life = fields.Float(string="Remaining Active Life (Year)")
    depreciation_end_date = fields.Date(
        string="Depreciation End Date",
        compute="_compute_depreciation_end_date",
        store=True,
        help="The date on which the asset's depreciation will end.",
    )
    afy_monthly_depreciation_value = fields.Float(string="Monthly Depreciation Value")
    afy_disposal_date = fields.Date(string="Disposal Date", tracking=True)
    afy_disposal_value = fields.Float(string="Disposal Value", tracking=True)

    def write(self, vals):
        res = super().write(vals)

        if vals.get('afy_disposal_value'):
            today = fields.Date.today()
            for asset in self:
                if not asset.afy_disposal_date:
                    asset.afy_disposal_date = today

                future_lines = asset.depreciation_move_ids.filtered(
                    lambda l: l.date and l.date > today
                )
                future_lines.write({'state': 'cancel'})

        return res

    @api.depends(
        'current_selected_variant_id.method_number',
        'current_selected_variant_id.method_period',
        'prorata_date',
    )
    def _compute_depreciation_end_date(self):
        for asset in self:
            variant = asset.current_selected_variant_id
            if asset.prorata_date and variant and variant.method_number and variant.method_period:
                duration_months = int(round(variant.method_number * int(variant.method_period)))
                asset.depreciation_end_date = asset.prorata_date + relativedelta(months=duration_months)
            else:
                asset.depreciation_end_date = False

    def compute_depreciation_board(self, date=False):
        super().compute_depreciation_board(date=date)
        for asset in self:
            moves = asset.depreciation_move_ids.sorted(
                key=lambda mv: (mv.date or fields.Date.min, mv.id)
            )
            if len(moves) > 1:
                asset.afy_monthly_depreciation_value = moves[1].amount_total
            elif moves:
                asset.afy_monthly_depreciation_value = moves[0].amount_total
            else:
                asset.afy_monthly_depreciation_value = 0.0
        return True

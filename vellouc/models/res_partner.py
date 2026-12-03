# VelloUC fields on companies. The VelloUC platform reads them (read only) through the JSON-2 API for every company
# tagged "VelloUC Reseller": the reseller code links the company to its VelloUC tenants; the helpline details and the
# app logo are shown in the Help panel of the VelloUC app for all of that reseller's customers.
import re

from odoo import api, fields, models
from odoo.exceptions import ValidationError

CODE = re.compile(r"^[a-z0-9][a-z0-9-]{1,30}$")


class ResPartner(models.Model):
    _inherit = "res.partner"

    vuc_reseller_code = fields.Char(
        "VelloUC reseller code", copy=False, index=True,
        help="Short code for this reseller on VelloUC, e.g. nexusip. Lower case letters, digits and -. "
             "It links the company to its VelloUC tenants - don't change it once it is in use.")
    vuc_help_phone = fields.Char("Helpline phone", help="Shown in the VelloUC app's Help panel.")
    vuc_help_email = fields.Char("Helpline email")
    vuc_help_web = fields.Char("Help website")
    vuc_help_hours = fields.Char("Helpline hours", help="e.g. Mon-Fri 8:30-17:30")
    vuc_help_note = fields.Text("Help note", help="A short line shown under the helpline details (optional).")
    vuc_app_logo = fields.Image(
        "Logo for the VelloUC app", max_width=512, max_height=512,
        help="Shown in the VelloUC app's Help panel. A wide logo on a transparent or white background works best. "
             "If empty, the company logo is used.")

    @api.constrains("vuc_reseller_code")
    def _check_vuc_reseller_code(self):
        for partner in self:
            code = partner.vuc_reseller_code
            if not code:
                continue
            if not CODE.match(code):
                raise ValidationError(
                    "VelloUC reseller code '%s': use lower case letters, digits and - only (2 to 31 characters), "
                    "e.g. nexusip." % code)
            if self.search_count([("vuc_reseller_code", "=", code), ("id", "!=", partner.id)]):
                raise ValidationError("VelloUC reseller code '%s' is already used by another company." % code)

    @api.onchange("vuc_reseller_code")
    def _onchange_vuc_reseller_code(self):
        if self.vuc_reseller_code:
            self.vuc_reseller_code = self.vuc_reseller_code.strip().lower()

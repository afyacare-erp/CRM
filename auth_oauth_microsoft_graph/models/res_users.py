# Copyright 2017 Graeme Gellatly
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

import requests

from odoo import models, api


class ResUsers(models.Model):
    _inherit = "res.users"

    def _auth_oauth_rpc(self, endpoint, access_token):
        if "graph.microsoft.com" in endpoint:
            response = requests.get(
                endpoint,
                headers={"Authorization": "Bearer {}".format(access_token)},
                timeout=10,
            )
            if response.ok:
                return response.json()
            return {"error": "invalid_request"}
        return super()._auth_oauth_rpc(endpoint, access_token)

    @api.model
    def _generate_signup_values(self, provider, validation, params):
        values = super()._generate_signup_values(provider, validation, params)
        values["email"] = validation.get("userPrincipalName", values["email"])
        values["login"] = values["email"]
        values["name"] = validation.get("displayName", values["email"])
        return values

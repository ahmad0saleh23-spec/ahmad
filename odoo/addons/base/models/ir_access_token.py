# Part of Odoo. See LICENSE file for full copyright and licensing details.
import typing

from datetime import datetime

from odoo import _, api, fields, models
from odoo.exceptions import AccessError, MissingError
from odoo.models import BaseModel
from odoo.tools.misc import hash_sign, verify_hash_signed


class IrAccessToken(models.Model):
    _name = 'ir.access.token'
    _description = 'Access Token'

    res_model = fields.Char('Resource Model', required=True)
    res_id = fields.Integer('Resource ID', required=True)
    scope = fields.Char('Scope', required=True)
    expiration = fields.Datetime('Expiration Datetime')
    owner_id = fields.Many2one('res.users')
    # Tokens are not stored.
    # However, it is necessary to maintain existing tokens as valid
    # and retain the ability to force the value of a token.
    raw_token = fields.Char('Raw Token', groups=fields.NO_ACCESS)
    token = fields.Char('Token', compute='_compute_token', groups=fields.NO_ACCESS)

    _composite_idx = models.Index('(res_model, res_id)')

    @api.autovacuum
    def _gc_access_token(self):
        self.search([('expiration', '<', fields.Datetime.now())]).unlink()

    @api.depends_context('uid')
    def _compute_token(self):
        # A ``MissingError`` will be raised if access token doesn't exist
        for access_token in self:
            if access_token.raw_token:
                access_token.token = access_token.raw_token
                continue
            # This ensures that if the data in the database is altered, it does not
            # change the intended behaviour of the token.
            # It is necessary to embedded the access token id in the payload.
            # Indeed, if there are two tokens that can grant access to the same
            # record, it must be possible to invalidate only one of the two.
            payload = (access_token.id, access_token.res_model, access_token.res_id, access_token.owner_id.id)
            access_token.token = hash_sign(
                self.env, access_token.scope, payload,
                expiration=access_token.expiration,
            )

    @api.model
    def _grant(self, record: BaseModel, scope: str, *,
        expiration: datetime | None, owner: BaseModel | None,
        raw_value: str | None) -> str:
        """ Generates a token to grant access to record for the given scope.

        :param record: Single record for which access is granted.
        :param scope: Access scope associated with the token.
        :param expiration: Optional expiration datetime for the token.
                           If False, the token does not expire.
        :param owner: Optional single record identifying the token owner.
        :param raw_value: Optional token value which must be forced.
        :return: Signed access token string.
        """
        record.ensure_one()

        if expiration and expiration < fields.Datetime.now():
            raise ValueError('Expiration cannot be in the past')  # noqa: EM101

        access_token = self.create({
            'res_model': record._name,
            'res_id': record.id,
            'scope': scope,
            'expiration': expiration.replace(microsecond=0) if expiration else False,
            'owner_id': owner.id if owner else False,
            'raw_token': raw_value,
        })

        return access_token.token

    @api.model
    def _use(self, token: str, scope: str) -> BaseModel:
        """ Use the token and get the referenced record (sudoed).

        :raises AccessError: If the token is invalid, expired, or does not match
                             the expected scope or payload.
                             If the owner of the token is not correct.
        """
        try:
            payload = verify_hash_signed(self.env, scope, token)  # Expiration is verified
            access_token_id, *_rest = payload
            access_token = self.browse(access_token_id)
        except TypeError:  # Expired token
            raise AccessError(_('Invalid token'))
        except ValueError:
            # The token is not in the correct format (maybe manually entered token)
            access_token = self.search([
                ('raw_token', '=', token),
                ('scope', '=', scope),
                '|',
                    ('expiration', '>=', fields.Datetime.now()),
                    ('expiration', '=', False),
            ], limit=1)

        # Recompute token and assert with the token used
        # ensures the integrity of values in the database
        try:
            if access_token.token != token or \
                (access_token.owner_id and access_token.owner_id != self.env.user):
                raise AccessError(_('Invalid token'))
        except MissingError:
            raise AccessError(_('Invalid token'))

        # Return the referenced record in sudo
        return self.env[access_token.res_model].browse(access_token.res_id).sudo()

    @api.model
    def _revoke(self, records: BaseModel, scope: str, *,
        owner: BaseModel | None) -> None:
        """ Ensures that tokens for the records and scope are invalidated. """
        access_tokens = self.search([
            ('res_model', '=', records._name),
            ('res_id', 'in', records._ids),
            ('scope', '=', scope),
            ('owner_id', '=', owner.id if owner else False),
        ])
        access_tokens.unlink()

    @api.model
    def _retrieve(self, record: BaseModel, scope: str, *,
        owner: BaseModel | None) -> str | typing.Literal[False]:
        """ Retrieve a token for the record and scope. """
        record.ensure_one()

        access_token = self.search([
            ('res_model', '=', record._name),
            ('res_id', '=', record.id),
            ('scope', '=', scope),
            ('owner_id', '=', owner.id if owner else False),
            '|',
                ('expiration', '>=', fields.Datetime.now()),
                ('expiration', '=', False),
        ], order='expiration desc nulls first', limit=1)

        return access_token.token

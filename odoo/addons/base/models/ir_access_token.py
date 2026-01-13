# Part of Odoo. See LICENSE file for full copyright and licensing details.
from datetime import datetime

from odoo import _, api, fields, models
from odoo.exceptions import UserError
from odoo.models import BaseModel
from odoo.tools.misc import hash_sign, verify_hash_signed


class IrAccessToken(models.Model):
    _name = 'ir.access.token'
    _description = 'Access Token'

    res_model = fields.Char('Resource Model', required=True, index=True)
    res_id = fields.Integer('Resource ID', required=True, index=True)
    scope = fields.Char('Scope', required=True)
    expiration = fields.Datetime('Expiration Datetime')
    owner_id = fields.Many2one('res.users')
    # Tokens are not stored.
    # However, it is necessary to maintain existing tokens as valid.
    # TODO: Remove `legacy_token` column and `_use_legacy` method
    # when there are no more legacy tokens.
    legacy_token = fields.Char('Legacy Token', groups=fields.NO_ACCESS)

    _unique_legacy_token_per_scope = models.Constraint(
        'unique(legacy_token, scope)',
        'Legacy access token should be unique in a scope',
    )

    @api.autovacuum
    def _gc_access_token(self):
        self.search([('expiration', '<', fields.Datetime.now())]).unlink()

    @api.model
    def _grant(self, record: BaseModel, scope: str, *,
        expiration: datetime | bool = False, owner: BaseModel | None = None) -> str | bool:
        """ Generates a token to grant access to record for the given scope.

        :param record: Single record for which access is granted.
        :param scope: Access scope associated with the token.
        :param expiration: Optional expiration datetime for the token.
                           If False, the token does not expire.
        :param owner: Optional single record identifying the token owner.
        :return: Signed access token string, or False of the record doesn't exist.
        """
        record.ensure_one()
        if not record.id:
            raise UserError(_('Cannot perform access token operation on a new record.'))  # noqa: EM101

        timestamp = None
        if expiration:
            timestamp = int(expiration.timestamp())
            expiration = datetime.fromtimestamp(timestamp)

        access_token = self.create({
            'res_model': record._name,
            'res_id': record.id,
            'scope': scope,
            'expiration': expiration,
            'owner_id': owner and owner.id,
        })

        # Generate a token based on these values
        # This ensures that if the data in the database is altered, it does not
        # change the intended behaviour of the token.
        # It is necessary to embedded the access token id in the payload.
        # Indeed, if there are two tokens that can grant access to the same
        # record, it must be possible to invalidate only one of the two.
        payload = (
            access_token.id, record._name, record.id,
            timestamp, owner and owner.id,
        )
        return hash_sign(self.env, scope, payload, expiration=expiration)

    @api.model
    def _add_legacy_token(self, record: BaseModel, scope: str, token: str, *,
        expiration: datetime | bool = False) -> None:
        """ Add a raw token value to access a record for the given scope. """
        record.ensure_one()
        if not record.id:
            raise UserError(_('Cannot perform access token operation on a new record.'))  # noqa: EM101

        self.create({
            'res_model': record._name,
            'res_id': record.id,
            'scope': scope,
            'expiration': expiration,
            'legacy_token': token,
        })

    @api.model
    def _use(self, token: str, scope: str, *,
        owner: BaseModel | None = None, sudo_record: bool = False) -> BaseModel:
        """ Use the token and get the referenced record.

        :param sudo_record: Determines whether the returned record should be sudoed.
        :raises ValueError: If the token is invalid, expired, or does not match
                            the expected scope or payload.
                            If the owner of the token is not correct.
        """
        try:
            payload = verify_hash_signed(self.env, scope, token)  # Expiration it verified
        except ValueError:  # If the token is not in the correct format
            payload = None

        if payload is None:
            return self._use_legacy(token, scope)  # Maybe a legacy token (no embedded information)

        access_token_id, res_model, res_id, timestamp, owner_id = payload

        expiration = False
        if timestamp:
            expiration = datetime.fromtimestamp(timestamp)

        if owner_id and (not owner or owner_id != owner.id):
            raise ValueError('Invalid Token Owner')  # noqa: EM101

        # Verify that the token provides access to the record to which it refers
        res = self.search_count([
            ('id', '=', access_token_id),
            # To ensure the integrity of the database
            # If system user change information, this will invalidate the token
            ('res_model', '=', res_model),
            ('res_id', '=', res_id),
            ('scope', '=', scope),
            ('owner_id', '=', owner_id),
            # Expiration is already checked in ``verify_hash_signed``
            # but it is necessary to check the database value for integrity
            ('expiration', '=', expiration),
        ], limit=1)
        if not res:
            raise ValueError('Invalid token')  # noqa: EM101

        return self.env[res_model].browse(res_id).sudo(sudo_record)

    @api.model
    def _use_legacy(self, token: str, scope: str, *,
        sudo_record: bool = True) -> BaseModel | None:
        """ Verify the token according raw value and get the referenced record.

        :param sudo_record: Determines whether the returned record should be sudoed.
        :raises ValueError: If the token is invalid, expired, or does not match
                            the expected scope.
        """
        access_token = self.search([
            ('legacy_token', '=', token),
            ('scope', '=', scope),
            '|',
                ('expiration', '>=', fields.Datetime.now()),
                ('expiration', '=', False),
        ], limit=1)
        if not access_token:
            raise ValueError('Invalid token')  # noqa: EM101

        return self.env[access_token.res_model].browse(access_token.res_id).sudo(sudo_record)

    @api.model
    def _revoke(self, record: BaseModel, scope: str, *,
        owner: BaseModel | None = None) -> None:
        """ Ensures that tokens for the record and scope are invalidated. """
        record.ensure_one()
        if not record.id:
            raise UserError(_('Cannot perform access token operation on a new record.'))  # noqa: EM101

        access_tokens = self.search([
            ('res_model', '=', record._name),
            ('res_id', '=', record.id),
            ('scope', '=', scope),
            ('owner_id', '=', owner and owner.id),
        ])
        access_tokens.unlink()

    @api.model
    def _retrieve(self, record: BaseModel, scope: str, *,
        owner: BaseModel | None = None) -> str | bool:
        """ Retrieve a token for the record and scope.

        :raises ValueError: If no token exists for the record with the scope.
        """
        record.ensure_one()
        if not record.id:
            raise UserError(_('Cannot perform access token operation on a new record.'))  # noqa: EM101

        access_token = self.search([
            ('res_model', '=', record._name),
            ('res_id', '=', record.id),
            ('scope', '=', scope),
            ('owner_id', '=', owner and owner.id),
            '|',
                ('expiration', '>=', fields.Datetime.now()),
                ('expiration', '=', False),
        ], order='expiration desc nulls first', limit=1)

        if not access_token:
            raise ValueError('No token present for this record')  # noqa: EM101

        if access_token.legacy_token:
            return access_token.legacy_token

        timestamp = None
        if access_token.expiration:
            timestamp = int(access_token.expiration.timestamp())

        payload = (access_token.id, record._name, record.id, timestamp, owner and owner.id)
        return hash_sign(self.env, scope, payload, expiration=access_token.expiration)

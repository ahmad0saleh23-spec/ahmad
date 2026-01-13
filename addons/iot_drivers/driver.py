# Part of Odoo. See LICENSE file for full copyright and licensing details.
import inspect
import logging
from threading import Thread, Event

from odoo.addons.iot_drivers.main import drivers, iot_devices
from odoo.addons.iot_drivers.event_manager import event_manager
from odoo.addons.iot_drivers.tools.helpers import toggleable
from odoo.tools.lru import LRU

_logger = logging.getLogger(__name__)


class Driver(Thread):
    """Hook to register the driver into the drivers list"""
    connection_type = ''
    priority = 0

    def __init__(self, identifier, device):
        super().__init__(daemon=True)
        self.dev = device
        self.device_identifier = identifier
        self.device_name = ''
        self.device_connection = ''
        self.device_type = ''
        self.device_manufacturer = ''
        self.data = {'value': '', 'result': ''}  # TODO: deprecate "value"?
        self._actions = {}
        self._stopped = Event()
        self._recent_action_ids = LRU(256)

    def __init_subclass__(cls):
        super().__init_subclass__()
        if not inspect.isabstract(cls) and cls not in drivers:
            drivers.append(cls)

    @classmethod
    def supported(cls, device):
        """
        On specific driver override this method to check if device is supported or not
        return True or False
        """
        return False

    @toggleable
    def action(self, data):
        """Helper function that calls a specific action method on the device.

        :param dict data: the action method name and the parameters to be passed to it
        :return: the result of the action method
        """
        if self._check_if_action_is_duplicate(data.get('action_unique_id')):
            return {'status': 'duplicate'}

        action = data.get('action', '')
        self.data["owner"] = data.get('session_id')

        base_response = {'action_args': {**data}, 'session_id': data.get('session_id')}
        try:
<<<<<<< 1be4d6c9a213611048df37545db42bf545c0d10e
            response = {'status': 'success', 'result': self._actions[action](data)}
            # printers and payment terminals handle their own events (low on paper, waiting for card, etc.)
            # we don't return `True` for them not to trigger `onSuccess` on the db: to let it wait for events
            if self.device_type in ["printer", "payment"]:
                response['result'] = "pending"
||||||| 2c0c26e6cc61f70c91617617ef77f23cfaa1dde6
            response = {'status': 'success', 'result': self._actions[action](data), 'action_args': {**data}}
=======
            response = {'status': 'success', 'result': self._actions[action](data), **base_response}
>>>>>>> 4cb0dcfaa3e6fbce13651755f9e33a227230f702
        except Exception as e:
            _logger.exception("Error while executing action %s with params %s", action, data)
<<<<<<< 1be4d6c9a213611048df37545db42bf545c0d10e
            response = {'status': 'error', 'result': str(e)}
||||||| 2c0c26e6cc61f70c91617617ef77f23cfaa1dde6
            response = {'status': 'error', 'result': str(e), 'action_args': {**data}}
=======
            response = {'status': 'error', 'result': str(e), **base_response}
>>>>>>> 4cb0dcfaa3e6fbce13651755f9e33a227230f702

        # Make response available to /event route or websocket
        # printers and payment terminals handle their own events (low on paper, waiting for card, etc.)
        # TODO: remove when v19.0 is deprecated - backward compat for db that don't handle longpolling direct response
        if self.device_type not in ["printer", "payment"]:
            event_manager.device_changed(self, response)

        return response

    def _check_if_action_is_duplicate(self, action_unique_id):
        if not action_unique_id:
            return False
        if action_unique_id in self._recent_action_ids:
            _logger.warning("Duplicate action %s received, ignoring", action_unique_id)
            return True
        self._recent_action_ids[action_unique_id] = action_unique_id
        return False

    def disconnect(self):
        self._stopped.set()
        del iot_devices[self.device_identifier]

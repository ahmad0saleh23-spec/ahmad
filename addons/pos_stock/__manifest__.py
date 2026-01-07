# Part of Odoo. See LICENSE file for full copyright and licensing details.

{
    'name': 'POS - Stock',
    'summary': 'Handle stock logic for POS.',
    'depends': ['stock_account', 'point_of_sale'],
    'auto_install': True,
    'data': [
        'security/pos_stock_security.xml',
        'security/ir.model.access.csv',
        'views/pos_order_view.xml',
        'views/product_view.xml',
        'views/pos_config_view.xml',
        'views/pos_session_view.xml',
        'views/res_config_settings_views.xml',
        'views/stock_reference_views.xml',
    ],
    'demo': [
        'data/pos_stock_data.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'pos_stock/static/src/**/*.js',
            'pos_stock/static/src/**/*.xml',
        ],
        # 'web.assets_tests': [
        #     'pos_stock/static/tests/tours/*.js',
        # ],
        # 'web.assets_unit_tests': [
        #     'pos_stock/static/tests/*.test.js',
        # ],
    },
    'author': 'Odoo S.A.',
    'license': 'LGPL-3',
}

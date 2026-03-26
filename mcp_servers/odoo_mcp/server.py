#!/usr/bin/env python3
"""
Odoo MCP Server - Gold Tier
MCP server for Odoo Community accounting integration via JSON-RPC
"""

import json
import xmlrpc.client
from datetime import datetime, timezone


class OdooClient:
    """Client for connecting to Odoo via JSON-RPC/XML-RPC"""

    def __init__(self, url, db, username, password):
        """
        Initialize Odoo client

        Args:
            url: Odoo server URL (e.g., http://localhost:8069)
            db: Database name
            username: Odoo username
            password: Odoo password/API key
        """
        self.url = url
        self.db = db
        self.username = username
        self.password = password
        self.uid = None
        self.models = None

        # Connect
        self._connect()

    def _connect(self):
        """Establish connection to Odoo"""
        try:
            # Common endpoint for authentication
            common = xmlrpc.client.ServerProxy(f'{self.url}/xmlrpc/2/common')

            # Authenticate
            self.uid = common.authenticate(self.db, self.username, self.password, {})

            if not self.uid:
                raise Exception("Authentication failed")

            # Models endpoint for operations
            self.models = xmlrpc.client.ServerProxy(f'{self.url}/xmlrpc/2/object')

            print(f"Connected to Odoo as user ID: {self.uid}")

        except Exception as e:
            raise Exception(f"Failed to connect to Odoo: {e}")

    def execute(self, model, method, *args, **kwargs):
        """
        Execute a method on an Odoo model

        Args:
            model: Model name (e.g., 'account.move')
            method: Method name (e.g., 'search', 'read', 'create')
            *args: Positional arguments
            **kwargs: Keyword arguments

        Returns:
            Result from Odoo
        """
        try:
            return self.models.execute_kw(
                self.db, self.uid, self.password,
                model, method, args, kwargs
            )
        except Exception as e:
            raise Exception(f"Odoo execute error: {e}")

    def search_read(self, model, domain=None, fields=None, limit=None):
        """
        Search and read records

        Args:
            model: Model name
            domain: Search domain (list of tuples)
            fields: Fields to read
            limit: Maximum number of records

        Returns:
            List of records
        """
        domain = domain or []
        fields = fields or []
        kwargs = {'fields': fields}
        if limit:
            kwargs['limit'] = limit

        return self.execute(model, 'search_read', domain, kwargs)

    def create(self, model, values):
        """
        Create a new record

        Args:
            model: Model name
            values: Dictionary of field values

        Returns:
            ID of created record
        """
        return self.execute(model, 'create', [values])

    def write(self, model, record_ids, values):
        """
        Update existing records

        Args:
            model: Model name
            record_ids: List of record IDs
            values: Dictionary of field values

        Returns:
            True if successful
        """
        return self.execute(model, 'write', [record_ids, values])

    def unlink(self, model, record_ids):
        """
        Delete records

        Args:
            model: Model name
            record_ids: List of record IDs

        Returns:
            True if successful
        """
        return self.execute(model, 'unlink', [record_ids])


class OdooAccountingMCP:
    """MCP Server for Odoo Accounting Operations"""

    def __init__(self, odoo_client):
        """
        Initialize MCP server

        Args:
            odoo_client: OdooClient instance
        """
        self.client = odoo_client

    def get_invoices(self, limit=10, state=None):
        """
        Get invoices from Odoo

        Args:
            limit: Maximum number of invoices
            state: Invoice state filter ('draft', 'posted', 'cancel')

        Returns:
            List of invoices
        """
        domain = [('move_type', '=', 'out_invoice')]
        if state:
            domain.append(('state', '=', state))

        fields = ['name', 'partner_id', 'invoice_date', 'amount_total', 'state']

        return self.client.search_read('account.move', domain, fields, limit)

    def get_bills(self, limit=10, state=None):
        """
        Get bills (vendor invoices) from Odoo

        Args:
            limit: Maximum number of bills
            state: Bill state filter

        Returns:
            List of bills
        """
        domain = [('move_type', '=', 'in_invoice')]
        if state:
            domain.append(('state', '=', state))

        fields = ['name', 'partner_id', 'invoice_date', 'amount_total', 'state']

        return self.client.search_read('account.move', domain, fields, limit)

    def get_payments(self, limit=10):
        """
        Get payments from Odoo

        Args:
            limit: Maximum number of payments

        Returns:
            List of payments
        """
        fields = ['name', 'partner_id', 'date', 'amount', 'state']

        return self.client.search_read('account.payment', [], fields, limit)

    def get_balance_sheet(self):
        """
        Get balance sheet summary

        Returns:
            Dictionary with assets, liabilities, equity
        """
        # This is a simplified version
        # In production, you'd query account.account and calculate balances

        return {
            'assets': self._get_account_balance('asset'),
            'liabilities': self._get_account_balance('liability'),
            'equity': self._get_account_balance('equity')
        }

    def get_profit_loss(self, date_from=None, date_to=None):
        """
        Get profit & loss statement

        Args:
            date_from: Start date
            date_to: End date

        Returns:
            Dictionary with revenue, expenses, profit
        """
        # Simplified version
        return {
            'revenue': self._get_account_balance('income', date_from, date_to),
            'expenses': self._get_account_balance('expense', date_from, date_to),
            'profit': 0  # Calculate: revenue - expenses
        }

    def _get_account_balance(self, account_type, date_from=None, date_to=None):
        """
        Get balance for account type

        Args:
            account_type: Type of account
            date_from: Start date
            date_to: End date

        Returns:
            Total balance
        """
        # This would query account.move.line and sum balances
        # Simplified for now
        return 0.0

    def create_invoice(self, partner_id, invoice_lines):
        """
        Create a new invoice

        Args:
            partner_id: Customer ID
            invoice_lines: List of invoice line dictionaries

        Returns:
            Invoice ID
        """
        values = {
            'partner_id': partner_id,
            'move_type': 'out_invoice',
            'invoice_line_ids': [(0, 0, line) for line in invoice_lines]
        }

        return self.client.create('account.move', values)

    def get_business_summary(self):
        """
        Get comprehensive business summary for CEO briefing

        Returns:
            Dictionary with key business metrics
        """
        try:
            # Get recent invoices
            invoices = self.get_invoices(limit=100, state='posted')
            total_revenue = sum(inv['amount_total'] for inv in invoices)

            # Get recent bills
            bills = self.get_bills(limit=100, state='posted')
            total_expenses = sum(bill['amount_total'] for bill in bills)

            # Get pending invoices
            pending_invoices = self.get_invoices(state='draft')

            # Get pending bills
            pending_bills = self.get_bills(state='draft')

            summary = {
                'timestamp': datetime.now(timezone.utc).isoformat(),
                'revenue': {
                    'total': total_revenue,
                    'invoice_count': len(invoices)
                },
                'expenses': {
                    'total': total_expenses,
                    'bill_count': len(bills)
                },
                'profit': total_revenue - total_expenses,
                'pending': {
                    'invoices': len(pending_invoices),
                    'bills': len(pending_bills)
                }
            }

            return summary

        except Exception as e:
            return {'error': str(e)}


def load_config():
    """Load Odoo configuration from file"""
    config_file = 'mcp_servers/odoo_mcp/config.json'

    try:
        with open(config_file, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        # Return default config
        return {
            'url': 'http://localhost:8069',
            'db': 'odoo',
            'username': 'admin',
            'password': 'admin'
        }


def save_default_config():
    """Save default configuration file"""
    import os
    os.makedirs('mcp_servers/odoo_mcp', exist_ok=True)

    config = {
        'url': 'http://localhost:8069',
        'db': 'odoo',
        'username': 'admin',
        'password': 'admin',
        'note': 'Update these values with your Odoo credentials'
    }

    with open('mcp_servers/odoo_mcp/config.json', 'w') as f:
        json.dump(config, f, indent=2)

    print("Default config saved to mcp_servers/odoo_mcp/config.json")


if __name__ == '__main__':
    print("Odoo MCP Server")
    print("=" * 50)

    # Save default config if not exists
    import os
    if not os.path.exists('mcp_servers/odoo_mcp/config.json'):
        save_default_config()

    # Load config
    config = load_config()

    print(f"\nConfiguration:")
    print(f"  URL: {config['url']}")
    print(f"  Database: {config['db']}")
    print(f"  Username: {config['username']}")

    print("\nTo use:")
    print("1. Install Odoo Community (https://www.odoo.com/)")
    print("2. Update config.json with your credentials")
    print("3. Import OdooAccountingMCP in your code")
    print("\nExample:")
    print("  from mcp_servers.odoo_mcp.server import OdooClient, OdooAccountingMCP")
    print("  client = OdooClient(url, db, username, password)")
    print("  mcp = OdooAccountingMCP(client)")
    print("  summary = mcp.get_business_summary()")

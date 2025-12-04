from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from crm.models import Client, Deal, Task, Activity
from crm.choices import (
    CLIENT_SOURCE_CHOICES,
    CLIENT_STATUS_CHOICES,
    DEAL_STAGE_CHOICES,
    ACTIVITY_TYPE_CHOICES,
)
from accounts.models import UserProfile
from accounts.choices import ROLE_CHOICES
from datetime import date, timedelta
from decimal import Decimal
import random


class Command(BaseCommand):
    help = 'Populates the database with test data (development only - creates test users with weak passwords)'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing data before populating',
        )

    def handle(self, *args, **options):
        if options['clear']:
            self.stdout.write('Clearing existing data...')
            Activity.objects.all().delete()
            Task.objects.all().delete()
            Deal.objects.all().delete()
            Client.objects.all().delete()
            UserProfile.objects.exclude(user__is_superuser=True).delete()
            User.objects.exclude(is_superuser=True).delete()
            self.stdout.write(self.style.SUCCESS('Data cleared'))

        # Create users with different roles
        self.stdout.write('Creating users...')
        
        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@crm.com',
                'first_name': 'Admin',
                'last_name': 'System',
            }
        )
        if created:
            admin_user.set_password('admin123')
            admin_user.save()
        admin_profile, _ = UserProfile.objects.get_or_create(
            user=admin_user,
            defaults={'role': 'admin'}
        )
        admin_profile.role = 'admin'
        admin_profile.save()

        manager1, created = User.objects.get_or_create(
            username='manager1',
            defaults={
                'email': 'manager1@crm.com',
                'first_name': 'John',
                'last_name': 'Manager',
            }
        )
        if created:
            manager1.set_password('manager123')
            manager1.save()
        manager1_profile, _ = UserProfile.objects.get_or_create(
            user=manager1,
            defaults={'role': 'manager'}
        )
        manager1_profile.role = 'manager'
        manager1_profile.save()

        manager2, created = User.objects.get_or_create(
            username='manager2',
            defaults={
                'email': 'manager2@crm.com',
                'first_name': 'Peter',
                'last_name': 'Manager',
            }
        )
        if created:
            manager2.set_password('manager123')
            manager2.save()
        manager2_profile, _ = UserProfile.objects.get_or_create(
            user=manager2,
            defaults={'role': 'manager'}
        )
        manager2_profile.role = 'manager'
        manager2_profile.save()

        viewer1, created = User.objects.get_or_create(
            username='viewer1',
            defaults={
                'email': 'viewer1@crm.com',
                'first_name': 'Anna',
                'last_name': 'Viewer',
            }
        )
        if created:
            viewer1.set_password('viewer123')
            viewer1.save()
        viewer1_profile, _ = UserProfile.objects.get_or_create(
            user=viewer1,
            defaults={'role': 'viewer'}
        )
        viewer1_profile.role = 'viewer'
        viewer1_profile.save()

        managers = [manager1, manager2]
        self.stdout.write(self.style.SUCCESS(f'Users created: {User.objects.count()}'))

        # Create clients
        self.stdout.write('Creating clients...')
        client_names = [
            ('TechService LLC', 'John Smith'),
            ('BuildMaterials Inc', 'Peter Johnson'),
            ('Global Solutions LLC', 'Michael Anderson'),
            ('TradeHouse LLC', 'David Williams'),
            ('Industry Corp', 'Robert Brown'),
            ('Logistics Plus LLC', 'William Davis'),
            ('Digital Innovations LLC', 'James Wilson'),
            ('Innovations LLC', 'Richard Moore'),
            ('Energy Corp', 'Joseph Taylor'),
            ('Construction LLC', 'Thomas Builder'),
        ]

        clients = []
        sources = [choice[0] for choice in CLIENT_SOURCE_CHOICES]
        statuses = [choice[0] for choice in CLIENT_STATUS_CHOICES]

        for company, name in client_names:
            client, created = Client.objects.get_or_create(
                name=name,
                defaults={
                    'company': company,
                    'email': f'{name.split()[0].lower()}@example.com',
                    'phone': f'+1{random.randint(2000000000, 9999999999)}',
                    'source': random.choice(sources),
                    'status': random.choice(statuses),
                    'manager': random.choice(managers),
                }
            )
            clients.append(client)

        self.stdout.write(self.style.SUCCESS(f'Clients created: {len(clients)}'))

        # Create deals
        self.stdout.write('Creating deals...')
        deal_titles = [
            'Equipment Supply',
            'Repair Works',
            'Consulting Services',
            'Website Development',
            'Marketing Services',
            'Staff Training',
            'Technical Support',
            'Software Development',
            'Design Project',
            'Company Audit',
        ]

        deals = []
        stages = [choice[0] for choice in DEAL_STAGE_CHOICES]
        
        for i, title in enumerate(deal_titles):
            client = random.choice(clients)
            deal, created = Deal.objects.get_or_create(
                title=title,
                client=client,
                defaults={
                    'amount': Decimal(random.randint(50000, 5000000)),
                    'stage': random.choice(stages),
                    'close_date': date.today() + timedelta(days=random.randint(-30, 60)) if random.choice([True, False]) else None,
                    'manager': client.manager,
                }
            )
            deals.append(deal)

        self.stdout.write(self.style.SUCCESS(f'Deals created: {len(deals)}'))

        # Create tasks
        self.stdout.write('Creating tasks...')
        task_titles = [
            'Call client',
            'Send commercial proposal',
            'Prepare contract',
            'Client meeting',
            'Send invoice',
            'Check payment',
            'Prepare report',
            'Update client information',
            'Agree on terms',
            'Product presentation',
        ]

        tasks = []
        for i, task_title in enumerate(task_titles):
            client = random.choice(clients)
            deal = random.choice(deals) if random.choice([True, False]) else None
            
            task, created = Task.objects.get_or_create(
                title=task_title,
                assigned_to=client.manager,
                defaults={
                    'due_date': date.today() + timedelta(days=random.randint(1, 30)),
                    'completed': random.choice([True, False]),
                    'comments': f'Task details: {task_title}. Priority: {random.choice(["High", "Medium", "Low"])}',
                    'client': client if not deal else None,
                    'deal': deal,
                }
            )
            tasks.append(task)

        self.stdout.write(self.style.SUCCESS(f'Tasks created: {len(tasks)}'))

        # Create activity history
        self.stdout.write('Creating activity history...')
        activity_types = [choice[0] for choice in ACTIVITY_TYPE_CHOICES]
        activities_count = 0

        for client in clients[:5]:  # For first 5 clients
            for _ in range(random.randint(2, 5)):
                activity_actions = [
                    f'Contacted client {client.name}',
                    f'Meeting scheduled with {client.company}',
                    f'Proposal sent to {client.name}',
                    f'Follow-up call with {client.company}',
                    f'Status update for {client.name}',
                ]
                Activity.objects.create(
                    user=client.manager,
                    client=client,
                    activity_type=random.choice(activity_types),
                    action=random.choice(activity_actions),
                    notes=f'Interaction notes regarding {client.company}',
                )
                activities_count += 1

        for deal in deals[:5]:  # For first 5 deals
            for _ in range(random.randint(1, 3)):
                deal_actions = [
                    f'Deal stage updated: {deal.title}',
                    f'Negotiation progress on {deal.title}',
                    f'Contract discussion for {deal.title}',
                    f'Payment received for {deal.title}',
                ]
                Activity.objects.create(
                    user=deal.manager,
                    deal=deal,
                    activity_type=random.choice(activity_types),
                    action=random.choice(deal_actions),
                    notes=f'Deal notes: {deal.title} - Amount: ${deal.amount:,.2f}',
                )
                activities_count += 1

        self.stdout.write(self.style.SUCCESS(f'Activities created: {activities_count}'))

        # Output final statistics
        self.stdout.write(self.style.SUCCESS('\n' + '='*50))
        self.stdout.write(self.style.SUCCESS('Database successfully populated!'))
        self.stdout.write(self.style.SUCCESS('='*50))
        self.stdout.write(f'Users: {User.objects.count()}')
        self.stdout.write(f'  - Administrators: {UserProfile.objects.filter(role="admin").count()}')
        self.stdout.write(f'  - Managers: {UserProfile.objects.filter(role="manager").count()}')
        self.stdout.write(f'  - Viewers: {UserProfile.objects.filter(role="viewer").count()}')
        self.stdout.write(f'Clients: {Client.objects.count()}')
        self.stdout.write(f'Deals: {Deal.objects.count()}')
        self.stdout.write(f'Tasks: {Task.objects.count()}')
        self.stdout.write(f'Activities: {Activity.objects.count()}')
        self.stdout.write(self.style.SUCCESS('\nTest accounts (for development only):'))
        self.stdout.write(self.style.WARNING('  ⚠️  WARNING: These are test passwords for development!'))
        self.stdout.write('  admin / admin123 (Administrator)')
        self.stdout.write('  manager1 / manager123 (Manager)')
        self.stdout.write('  manager2 / manager123 (Manager)')
        self.stdout.write('  viewer1 / viewer123 (Viewer)')


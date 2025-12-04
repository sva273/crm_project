# Client sources
CLIENT_SOURCE_CHOICES = [
    ('ads', 'Advertising'),
    ('website', 'Website'),
    ('cold_call', 'Cold Call'),
    ('referral', 'Referral'),
    ('social_media', 'Social Media'),
    ('exhibition', 'Exhibition'),
    ('other', 'Other'),
]

# Client statuses
CLIENT_STATUS_CHOICES = [
    ('new', 'New'),
    ('in_progress', 'In Progress'),
    ('qualified', 'Qualified'),
    ('proposal', 'Proposal Sent'),
    ('negotiation', 'Negotiation'),
    ('success', 'Success'),
    ('lost', 'Lost'),
    ('inactive', 'Inactive'),
]

# Deal stages
DEAL_STAGE_CHOICES = [
    ('contact', 'Contact'),
    ('qualification', 'Qualification'),
    ('proposal', 'Proposal'),
    ('negotiation', 'Negotiation'),
    ('contract', 'Contract'),
    ('invoice', 'Invoice'),
    ('payment', 'Payment'),
    ('closed_won', 'Closed Won'),
    ('closed_lost', 'Closed Lost'),
]

# Activity types
ACTIVITY_TYPE_CHOICES = [
    ('status_change', 'Status Change'),
    ('call', 'Call'),
    ('email', 'Email'),
    ('meeting', 'Meeting'),
    ('comment', 'Comment'),
    ('note', 'Note'),
    ('document', 'Document'),
    ('other', 'Other'),
]

# Task priorities (for future use)
TASK_PRIORITY_CHOICES = [
    ('low', 'Low'),
    ('medium', 'Medium'),
    ('high', 'High'),
    ('urgent', 'Urgent'),
]


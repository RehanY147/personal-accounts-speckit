"""seed categories

Revision ID: 002
Revises: 001
Create Date: 2026-05-26
"""
import uuid
from alembic import op

revision = "002"
down_revision = "001"
branch_labels = None
depends_on = None

# Root category IDs
CAT_HOUSING = uuid.UUID("a1000001-0000-4000-8000-000000000001")
CAT_FOOD = uuid.UUID("a1000002-0000-4000-8000-000000000002")
CAT_TRANSPORT = uuid.UUID("a1000003-0000-4000-8000-000000000003")
CAT_HEALTH = uuid.UUID("a1000004-0000-4000-8000-000000000004")
CAT_ENTERTAINMENT = uuid.UUID("a1000005-0000-4000-8000-000000000005")
CAT_SHOPPING = uuid.UUID("a1000006-0000-4000-8000-000000000006")
CAT_PERSONAL_CARE = uuid.UUID("a1000007-0000-4000-8000-000000000007")
CAT_EDUCATION = uuid.UUID("a1000008-0000-4000-8000-000000000008")
CAT_TRAVEL = uuid.UUID("a1000009-0000-4000-8000-000000000009")
CAT_FINANCE = uuid.UUID("a1000010-0000-4000-8000-000000000010")
CAT_INCOME = uuid.UUID("a1000011-0000-4000-8000-000000000011")
CAT_OTHER = uuid.UUID("a1000012-0000-4000-8000-000000000012")

# Housing children
CAT_RENT = uuid.UUID("b1000101-0000-4000-8000-000000000101")
CAT_UTILITIES = uuid.UUID("b1000102-0000-4000-8000-000000000102")
CAT_INTERNET = uuid.UUID("b1000103-0000-4000-8000-000000000103")
CAT_MAINTENANCE = uuid.UUID("b1000104-0000-4000-8000-000000000104")
CAT_HOME_INSURANCE = uuid.UUID("b1000105-0000-4000-8000-000000000105")

# Food & Dining children
CAT_GROCERIES = uuid.UUID("b1000201-0000-4000-8000-000000000201")
CAT_RESTAURANTS = uuid.UUID("b1000202-0000-4000-8000-000000000202")
CAT_COFFEE = uuid.UUID("b1000203-0000-4000-8000-000000000203")
CAT_WORK_LUNCHES = uuid.UUID("b1000204-0000-4000-8000-000000000204")

# Transportation children
CAT_FUEL = uuid.UUID("b1000301-0000-4000-8000-000000000301")
CAT_PUBLIC_TRANSIT = uuid.UUID("b1000302-0000-4000-8000-000000000302")
CAT_RIDESHARING = uuid.UUID("b1000303-0000-4000-8000-000000000303")
CAT_PARKING = uuid.UUID("b1000304-0000-4000-8000-000000000304")
CAT_VEHICLE_MAINTENANCE = uuid.UUID("b1000305-0000-4000-8000-000000000305")
CAT_VEHICLE_INSURANCE = uuid.UUID("b1000306-0000-4000-8000-000000000306")

# Health children
CAT_DOCTOR = uuid.UUID("b1000401-0000-4000-8000-000000000401")
CAT_PHARMACY = uuid.UUID("b1000402-0000-4000-8000-000000000402")
CAT_DENTAL = uuid.UUID("b1000403-0000-4000-8000-000000000403")
CAT_VISION = uuid.UUID("b1000404-0000-4000-8000-000000000404")
CAT_GYM = uuid.UUID("b1000405-0000-4000-8000-000000000405")
CAT_HEALTH_INSURANCE = uuid.UUID("b1000406-0000-4000-8000-000000000406")

# Entertainment children
CAT_STREAMING = uuid.UUID("b1000501-0000-4000-8000-000000000501")
CAT_MOVIES = uuid.UUID("b1000502-0000-4000-8000-000000000502")
CAT_HOBBIES = uuid.UUID("b1000503-0000-4000-8000-000000000503")
CAT_BOOKS_MUSIC = uuid.UUID("b1000504-0000-4000-8000-000000000504")
CAT_GAMES = uuid.UUID("b1000505-0000-4000-8000-000000000505")

# Shopping children
CAT_CLOTHING = uuid.UUID("b1000601-0000-4000-8000-000000000601")
CAT_ELECTRONICS = uuid.UUID("b1000602-0000-4000-8000-000000000602")
CAT_HOUSEHOLD = uuid.UUID("b1000603-0000-4000-8000-000000000603")
CAT_GIFTS = uuid.UUID("b1000604-0000-4000-8000-000000000604")

# Personal Care children
CAT_HAIRCUT = uuid.UUID("b1000701-0000-4000-8000-000000000701")
CAT_SKINCARE = uuid.UUID("b1000702-0000-4000-8000-000000000702")
CAT_WELLNESS = uuid.UUID("b1000703-0000-4000-8000-000000000703")

# Education children
CAT_TUITION = uuid.UUID("b1000801-0000-4000-8000-000000000801")
CAT_BOOKS_SUPPLIES = uuid.UUID("b1000802-0000-4000-8000-000000000802")
CAT_ONLINE_LEARNING = uuid.UUID("b1000803-0000-4000-8000-000000000803")

# Travel children
CAT_FLIGHTS = uuid.UUID("b1000901-0000-4000-8000-000000000901")
CAT_ACCOMMODATION = uuid.UUID("b1000902-0000-4000-8000-000000000902")
CAT_CAR_RENTAL = uuid.UUID("b1000903-0000-4000-8000-000000000903")
CAT_ACTIVITIES = uuid.UUID("b1000904-0000-4000-8000-000000000904")

# Finance children
CAT_BANK_FEES = uuid.UUID("b1001001-0000-4000-8000-000000001001")
CAT_LOAN = uuid.UUID("b1001002-0000-4000-8000-000000001002")
CAT_INVESTMENT = uuid.UUID("b1001003-0000-4000-8000-000000001003")
CAT_TAX = uuid.UUID("b1001004-0000-4000-8000-000000001004")

# Income children
CAT_SALARY = uuid.UUID("b1001101-0000-4000-8000-000000001101")
CAT_FREELANCE = uuid.UUID("b1001102-0000-4000-8000-000000001102")
CAT_INVESTMENT_RETURNS = uuid.UUID("b1001103-0000-4000-8000-000000001103")
CAT_RENTAL_INCOME = uuid.UUID("b1001104-0000-4000-8000-000000001104")
CAT_OTHER_INCOME = uuid.UUID("b1001105-0000-4000-8000-000000001105")

# Other children
CAT_MISCELLANEOUS = uuid.UUID("b1001201-0000-4000-8000-000000001201")


def upgrade() -> None:
    op.execute(
        f"""
        INSERT INTO categories (id, name, color, parent_id, sort_order) VALUES
        ('{CAT_HOUSING}',       'Housing',           '#1E88E5', NULL, 1),
        ('{CAT_FOOD}',          'Food & Dining',      '#FF5722', NULL, 2),
        ('{CAT_TRANSPORT}',     'Transportation',     '#43A047', NULL, 3),
        ('{CAT_HEALTH}',        'Health',             '#E91E63', NULL, 4),
        ('{CAT_ENTERTAINMENT}', 'Entertainment',      '#9C27B0', NULL, 5),
        ('{CAT_SHOPPING}',      'Shopping',           '#FB8C00', NULL, 6),
        ('{CAT_PERSONAL_CARE}', 'Personal Care',      '#00BCD4', NULL, 7),
        ('{CAT_EDUCATION}',     'Education',          '#3F51B5', NULL, 8),
        ('{CAT_TRAVEL}',        'Travel',             '#009688', NULL, 9),
        ('{CAT_FINANCE}',       'Finance',            '#607D8B', NULL, 10),
        ('{CAT_INCOME}',        'Income',             '#7CB342', NULL, 11),
        ('{CAT_OTHER}',         'Other',              '#9E9E9E', NULL, 12),

        ('{CAT_RENT}',              'Rent/Mortgage',       '#1E88E5', '{CAT_HOUSING}',       1),
        ('{CAT_UTILITIES}',         'Utilities',           '#1E88E5', '{CAT_HOUSING}',       2),
        ('{CAT_INTERNET}',          'Internet & Phone',    '#1E88E5', '{CAT_HOUSING}',       3),
        ('{CAT_MAINTENANCE}',       'Maintenance & Repairs','#1E88E5', '{CAT_HOUSING}',      4),
        ('{CAT_HOME_INSURANCE}',    'Home Insurance',      '#1E88E5', '{CAT_HOUSING}',       5),

        ('{CAT_GROCERIES}',         'Groceries',           '#FF5722', '{CAT_FOOD}',          1),
        ('{CAT_RESTAURANTS}',       'Restaurants & Takeout','#FF5722', '{CAT_FOOD}',         2),
        ('{CAT_COFFEE}',            'Coffee & Drinks',     '#FF5722', '{CAT_FOOD}',          3),
        ('{CAT_WORK_LUNCHES}',      'Work Lunches',        '#FF5722', '{CAT_FOOD}',          4),

        ('{CAT_FUEL}',              'Fuel',                '#43A047', '{CAT_TRANSPORT}',     1),
        ('{CAT_PUBLIC_TRANSIT}',    'Public Transit',      '#43A047', '{CAT_TRANSPORT}',     2),
        ('{CAT_RIDESHARING}',       'Ride-sharing',        '#43A047', '{CAT_TRANSPORT}',     3),
        ('{CAT_PARKING}',           'Parking',             '#43A047', '{CAT_TRANSPORT}',     4),
        ('{CAT_VEHICLE_MAINTENANCE}','Vehicle Maintenance','#43A047', '{CAT_TRANSPORT}',     5),
        ('{CAT_VEHICLE_INSURANCE}', 'Vehicle Insurance',   '#43A047', '{CAT_TRANSPORT}',     6),

        ('{CAT_DOCTOR}',            'Doctor & Specialist', '#E91E63', '{CAT_HEALTH}',        1),
        ('{CAT_PHARMACY}',          'Pharmacy & Medication','#E91E63', '{CAT_HEALTH}',       2),
        ('{CAT_DENTAL}',            'Dental',              '#E91E63', '{CAT_HEALTH}',        3),
        ('{CAT_VISION}',            'Vision',              '#E91E63', '{CAT_HEALTH}',        4),
        ('{CAT_GYM}',               'Gym & Fitness',       '#E91E63', '{CAT_HEALTH}',        5),
        ('{CAT_HEALTH_INSURANCE}',  'Health Insurance',    '#E91E63', '{CAT_HEALTH}',        6),

        ('{CAT_STREAMING}',         'Streaming Services',  '#9C27B0', '{CAT_ENTERTAINMENT}', 1),
        ('{CAT_MOVIES}',            'Movies & Events',     '#9C27B0', '{CAT_ENTERTAINMENT}', 2),
        ('{CAT_HOBBIES}',           'Hobbies',             '#9C27B0', '{CAT_ENTERTAINMENT}', 3),
        ('{CAT_BOOKS_MUSIC}',       'Books & Music',       '#9C27B0', '{CAT_ENTERTAINMENT}', 4),
        ('{CAT_GAMES}',             'Games',               '#9C27B0', '{CAT_ENTERTAINMENT}', 5),

        ('{CAT_CLOTHING}',          'Clothing & Accessories','#FB8C00', '{CAT_SHOPPING}',    1),
        ('{CAT_ELECTRONICS}',       'Electronics',         '#FB8C00', '{CAT_SHOPPING}',      2),
        ('{CAT_HOUSEHOLD}',         'Household Items',     '#FB8C00', '{CAT_SHOPPING}',      3),
        ('{CAT_GIFTS}',             'Gifts',               '#FB8C00', '{CAT_SHOPPING}',      4),

        ('{CAT_HAIRCUT}',           'Haircut & Grooming',  '#00BCD4', '{CAT_PERSONAL_CARE}', 1),
        ('{CAT_SKINCARE}',          'Skincare & Beauty',   '#00BCD4', '{CAT_PERSONAL_CARE}', 2),
        ('{CAT_WELLNESS}',          'Wellness & Spa',      '#00BCD4', '{CAT_PERSONAL_CARE}', 3),

        ('{CAT_TUITION}',           'Tuition & Courses',   '#3F51B5', '{CAT_EDUCATION}',     1),
        ('{CAT_BOOKS_SUPPLIES}',    'Books & Supplies',    '#3F51B5', '{CAT_EDUCATION}',     2),
        ('{CAT_ONLINE_LEARNING}',   'Online Learning',     '#3F51B5', '{CAT_EDUCATION}',     3),

        ('{CAT_FLIGHTS}',           'Flights',             '#009688', '{CAT_TRAVEL}',        1),
        ('{CAT_ACCOMMODATION}',     'Accommodation',       '#009688', '{CAT_TRAVEL}',        2),
        ('{CAT_CAR_RENTAL}',        'Car Rental',          '#009688', '{CAT_TRAVEL}',        3),
        ('{CAT_ACTIVITIES}',        'Activities & Tours',  '#009688', '{CAT_TRAVEL}',        4),

        ('{CAT_BANK_FEES}',         'Bank Fees',           '#607D8B', '{CAT_FINANCE}',       1),
        ('{CAT_LOAN}',              'Loan Repayment',      '#607D8B', '{CAT_FINANCE}',       2),
        ('{CAT_INVESTMENT}',        'Investment',          '#607D8B', '{CAT_FINANCE}',       3),
        ('{CAT_TAX}',               'Tax',                 '#607D8B', '{CAT_FINANCE}',       4),

        ('{CAT_SALARY}',            'Salary',              '#7CB342', '{CAT_INCOME}',        1),
        ('{CAT_FREELANCE}',         'Freelance',           '#7CB342', '{CAT_INCOME}',        2),
        ('{CAT_INVESTMENT_RETURNS}','Investment Returns',  '#7CB342', '{CAT_INCOME}',        3),
        ('{CAT_RENTAL_INCOME}',     'Rental Income',       '#7CB342', '{CAT_INCOME}',        4),
        ('{CAT_OTHER_INCOME}',      'Other Income',        '#7CB342', '{CAT_INCOME}',        5),

        ('{CAT_MISCELLANEOUS}',     'Miscellaneous',       '#9E9E9E', '{CAT_OTHER}',         1)
        """
    )


def downgrade() -> None:
    op.execute(
        f"""
        DELETE FROM categories WHERE id IN (
            '{CAT_MISCELLANEOUS}',
            '{CAT_OTHER_INCOME}', '{CAT_RENTAL_INCOME}', '{CAT_INVESTMENT_RETURNS}',
            '{CAT_FREELANCE}', '{CAT_SALARY}',
            '{CAT_TAX}', '{CAT_INVESTMENT}', '{CAT_LOAN}', '{CAT_BANK_FEES}',
            '{CAT_ACTIVITIES}', '{CAT_CAR_RENTAL}', '{CAT_ACCOMMODATION}', '{CAT_FLIGHTS}',
            '{CAT_ONLINE_LEARNING}', '{CAT_BOOKS_SUPPLIES}', '{CAT_TUITION}',
            '{CAT_WELLNESS}', '{CAT_SKINCARE}', '{CAT_HAIRCUT}',
            '{CAT_GIFTS}', '{CAT_HOUSEHOLD}', '{CAT_ELECTRONICS}', '{CAT_CLOTHING}',
            '{CAT_GAMES}', '{CAT_BOOKS_MUSIC}', '{CAT_HOBBIES}', '{CAT_MOVIES}', '{CAT_STREAMING}',
            '{CAT_HEALTH_INSURANCE}', '{CAT_GYM}', '{CAT_VISION}', '{CAT_DENTAL}',
            '{CAT_PHARMACY}', '{CAT_DOCTOR}',
            '{CAT_VEHICLE_INSURANCE}', '{CAT_VEHICLE_MAINTENANCE}', '{CAT_PARKING}',
            '{CAT_RIDESHARING}', '{CAT_PUBLIC_TRANSIT}', '{CAT_FUEL}',
            '{CAT_WORK_LUNCHES}', '{CAT_COFFEE}', '{CAT_RESTAURANTS}', '{CAT_GROCERIES}',
            '{CAT_HOME_INSURANCE}', '{CAT_MAINTENANCE}', '{CAT_INTERNET}',
            '{CAT_UTILITIES}', '{CAT_RENT}',
            '{CAT_OTHER}', '{CAT_INCOME}', '{CAT_FINANCE}', '{CAT_TRAVEL}',
            '{CAT_EDUCATION}', '{CAT_PERSONAL_CARE}', '{CAT_SHOPPING}', '{CAT_ENTERTAINMENT}',
            '{CAT_HEALTH}', '{CAT_TRANSPORT}', '{CAT_FOOD}', '{CAT_HOUSING}'
        )
        """
    )

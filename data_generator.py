"""
Генератор синтетичних даних для дейтинг-сервісу (Варіант 16).

Довідники (dimensions): locations, subscription_tiers, profiles
Факти (facts):          matches, messages_sent
Додаткове завдання:     app_reviews (відгуки користувачів про застосунок)

Дані навмисно "брудні": ~10% email = NULL, ~5% дублікатів профілів,
~20% порожніх коментарів у відгуках. Чистимо їх пізніше в dbt (ЛР2).
"""
import os
import random

import pandas as pd
from faker import Faker

fake = Faker('uk_UA')
Faker.seed(42)
random.seed(42)

DATA_LAKE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data_lake')


# ==========================================
# 1. ДОВІДНИКИ (DIMENSIONS)
# ==========================================

def generate_locations():
    print("Генеруємо локації...")
    cities = [
        ('Київ', 'Київська'), ('Львів', 'Львівська'), ('Одеса', 'Одеська'),
        ('Харків', 'Харківська'), ('Дніпро', 'Дніпропетровська'),
        ('Вінниця', 'Вінницька'), ('Івано-Франківськ', 'Івано-Франківська'),
        ('Тернопіль', 'Тернопільська'), ('Ужгород', 'Закарпатська'),
        ('Чернівці', 'Чернівецька'), ('Луцьк', 'Волинська'), ('Рівне', 'Рівненська'),
    ]
    return pd.DataFrame([
        {'location_id': i + 1, 'city': city, 'region': region, 'country': 'Україна'}
        for i, (city, region) in enumerate(cities)
    ])


def generate_subscription_tiers():
    print("Генеруємо рівні підписки...")
    tiers = [
        ('Free', 0.00, 5, False),
        ('Plus', 199.00, 50, False),
        ('Gold', 399.00, 200, True),
        ('Platinum', 699.00, 1000, True),
    ]
    return pd.DataFrame([
        {'tier_id': i + 1, 'tier_name': name, 'monthly_price': price,
         'daily_likes_limit': likes, 'can_see_who_liked': see}
        for i, (name, price, likes, see) in enumerate(tiers)
    ])


def generate_profiles(n, location_ids, tier_ids):
    print(f"Генеруємо {n} профілів (з 'брудними' даними)...")
    data = []
    for i in range(1, n + 1):
        gender = random.choice(['male', 'female'])
        name = fake.name_male() if gender == 'male' else fake.name_female()
        data.append({
            'profile_id': i,
            'full_name': name,
            # ~10% email відсутні — перевіримо dbt-тестом у ЛР3
            'email': fake.email() if random.random() > 0.1 else None,
            'gender': gender,
            'birth_date': fake.date_of_birth(minimum_age=18, maximum_age=55),
            'location_id': random.choice(location_ids),                       # FK
            'tier_id': random.choices(tier_ids, weights=[60, 20, 15, 5])[0],  # FK
            'registration_date': fake.date_between(start_date='-2y', end_date='today'),
        })
    df = pd.DataFrame(data)
    # ~5% дублікатів (приберемо через ROW_NUMBER() у dbt)
    duplicates = df.sample(frac=0.05, random_state=42)
    return pd.concat([df, duplicates], ignore_index=True)


# ==========================================
# 2. ФАКТИ (FACTS)
# ==========================================

def generate_matches(n, profile_ids):
    print(f"Генеруємо {n} метчів...")
    data = []
    for _ in range(n):
        p1, p2 = random.sample(profile_ids, 2)
        data.append({
            'match_id': fake.uuid4(),
            'profile_id_1': p1,  # FK
            'profile_id_2': p2,  # FK
            'matched_at': fake.date_time_between(start_date='-1y', end_date='now'),
            'status': random.choices(['active', 'unmatched', 'blocked'], weights=[75, 20, 5])[0],
        })
    return pd.DataFrame(data)


def generate_messages_sent(n, df_matches):
    print(f"Генеруємо {n} повідомлень...")
    matches = df_matches[['match_id', 'profile_id_1', 'profile_id_2', 'matched_at']].to_dict('records')
    data = []
    for _ in range(n):
        m = random.choice(matches)
        sender, receiver = random.sample([m['profile_id_1'], m['profile_id_2']], 2)
        data.append({
            'message_id': fake.uuid4(),
            'match_id': m['match_id'],         # FK
            'sender_profile_id': sender,       # FK
            'receiver_profile_id': receiver,   # FK
            'sent_at': fake.date_time_between(start_date=m['matched_at'], end_date='now'),
            'message_length': random.randint(1, 500),
            'is_read': random.choice([True, True, True, False]),
        })
    return pd.DataFrame(data)


def generate_app_reviews(n, profile_ids):
    """Додаткове завдання ЛР1: відгуки про застосунок (~20% коментарів порожні)."""
    print(f"Генеруємо {n} відгуків...")
    data = []
    for _ in range(n):
        data.append({
            'review_id': fake.uuid4(),
            'profile_id': random.choice(profile_ids),  # FK
            'rating': random.randint(1, 5),
            'comment': fake.sentence(nb_words=10) if random.random() > 0.2 else None,
            'review_date': fake.date_time_between(start_date='-1y', end_date='now'),
        })
    return pd.DataFrame(data)


# ==========================================
# 3. ЗАПУСК
# ==========================================

def generate_all():
    """Повертає словник {назва_таблиці: DataFrame}."""
    df_locations = generate_locations()
    df_tiers = generate_subscription_tiers()
    df_profiles = generate_profiles(1000, df_locations['location_id'].tolist(),
                                    df_tiers['tier_id'].tolist())
    profile_ids = df_profiles['profile_id'].unique().tolist()
    df_matches = generate_matches(4000, profile_ids)
    df_messages = generate_messages_sent(15000, df_matches)
    df_reviews = generate_app_reviews(1500, profile_ids)
    return {
        'locations': df_locations,
        'subscription_tiers': df_tiers,
        'profiles': df_profiles,
        'matches': df_matches,
        'messages_sent': df_messages,
        'app_reviews': df_reviews,
    }


def save_to_data_lake(tables):
    os.makedirs(DATA_LAKE_DIR, exist_ok=True)
    for name, df in tables.items():
        df.to_parquet(os.path.join(DATA_LAKE_DIR, f'raw_{name}.parquet'), index=False)
    print(f"Готово! Parquet-файли збережено в {DATA_LAKE_DIR}")


if __name__ == '__main__':
    tables = generate_all()
    for name, df in tables.items():
        print(f"  {name}: {len(df)} рядків")
    save_to_data_lake(tables)

import pandas as pd
from faker import Faker
import hashlib
import random
from datetime import datetime

# Initialize Faker
fake = Faker()
Faker.seed(42)  # For reproducibility

def generate_dummy_data(num_records=10):
    """Generates a DataFrame with dummy PII data."""
    data = []
    for _ in range(num_records):
        data.append({
            "User ID": fake.uuid4(),
            "Full Name": fake.name(),
            "Email": fake.email(),
            "Phone Number": fake.phone_number(),
            "Date of Birth": fake.date_of_birth(minimum_age=18, maximum_age=80).strftime("%Y-%m-%d"),
            "IP Address": fake.ipv4(),
            "Salary": random.randint(30000, 150000)
        })
    return pd.DataFrame(data)

# --- Masking Techniques ---

def mask_email(email):
    """
    Masks email address.
    Example: johndoe@example.com -> j*****e@example.com
    """
    try:
        username, domain = email.split('@')
        if len(username) > 2:
            masked_username = username[0] + '*' * (len(username) - 2) + username[-1]
        else:
            masked_username = username[0] + '*'
        return f"{masked_username}@{domain}"
    except:
        return email

def redact_phone(phone):
    """
    Redacts phone number, keeping only the last 4 digits.
    Example: 123-456-7890 -> ***-***-7890
    """
    if not phone:
        return phone
    # Simple implementation: keep last 4 chars, mask the rest
    return '*' * (len(phone) - 4) + phone[-4:]

def hash_identifier(value, salt="somesalt"):
    """
    Hashes a value using SHA-256 for pseudonymization.
    """
    return hashlib.sha256((str(value) + salt).encode()).hexdigest()

def generalize_age(dob_str):
    """
    Converts Date of Birth to an Age Bracket.
    Example: 1990-01-01 -> '30-40'
    """
    try:
        dob = datetime.strptime(dob_str, "%Y-%m-%d")
        today = datetime.today()
        age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
        
        # Define buckets
        if age < 20: return "Under 20"
        elif 20 <= age < 30: return "20-29"
        elif 30 <= age < 40: return "30-39"
        elif 40 <= age < 50: return "40-49"
        elif 50 <= age < 60: return "50-59"
        else: return "60+"
    except:
        return "Unknown"

def apply_data_masking(df):
    """Applies various masking techniques to the DataFrame."""
    masked_df = df.copy()
    
    # 1. Pseudonymization (Hashing)
    masked_df['User ID'] = masked_df['User ID'].apply(lambda x: hash_identifier(x))
    
    # 2. Redaction (Masking)
    masked_df['Email'] = masked_df['Email'].apply(mask_email)
    masked_df['Phone Number'] = masked_df['Phone Number'].apply(redact_phone)
    
    # 3. Generalization
    masked_df['Age Group'] = masked_df['Date of Birth'].apply(generalize_age)
    # Remove the original DOB column to ensure privacy
    masked_df.drop(columns=['Date of Birth'], inplace=True)
    
    # 4. Suppression (Dropping unnecessary sensitive columns)
    # Let's say IP Address is not needed for analysis, so we suppress it.
    masked_df.drop(columns=['IP Address'], inplace=True)
    
    # 5. Perturbation (Optional - e.g. adding noise to Salary)
    # Here we just round it to nearest thousand to make it less precise
    masked_df['Salary'] = masked_df['Salary'].apply(lambda x: round(x, -3))
    
    return masked_df

if __name__ == "__main__":
    print("Generating Dummy Data...")
    original_df = generate_dummy_data(5)
    
    print("\n--- Original Data (First 5 records) ---")
    print(original_df.to_string())
    
    print("\nApplying Data Masking Techniques...")
    masked_df = apply_data_masking(original_df)
    
    print("\n--- Masked Data (First 5 records) ---")
    print(masked_df.to_string())
    
    print("\nSummary of Techniques Used:")
    print("1. Pseudonymization: User ID hashed.")
    print("2. Redaction: Email and Phone partially hidden.")
    print("3. Generalization: DOB converted to Age Group.")
    print("4. Suppression: IP Address column removed.")
    print("5. Perturbation: Salary rounded to nearest 1000.")

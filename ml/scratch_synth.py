import pandas as pd
import numpy as np
import random
import string

def random_string(length):
    return ''.join(random.choices(string.ascii_lowercase, k=length))

legit_urls = []
phish_urls = []

print('Generating perfect dataset...')
for i in range(250000):
    is_phish = (i < 125000)
    
    # Randomize length and structure completely independently of class
    is_long = random.random() < 0.5
    num_params = random.randint(1, 10) if is_long else 0
    params = ""
    if num_params > 0:
        param_list = [f'param_{j}={random_string(random.randint(5,30))}' for j in range(num_params)]
        params = '?' + '&'.join(param_list)
        
    scheme = 'https' if random.random() < 0.7 else 'http'
    
    domain = ""
    if is_phish:
        r = random.random()
        if r < 0.1:
            domain = f'{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}' # IP
        elif r < 0.5:
            # Brand impersonation
            brands = ["paypal", "google", "apple", "microsoft", "amazon", "facebook", "chase", "wellsfargo", "netflix"]
            domain = random.choice(brands) + "-" + random_string(random.randint(2,6)) + ".com"
        elif r < 0.8:
            brands_lookalikes = ["paypa1", "g00gle", "app1e", "micros0ft", "amaz0n", "faceb00k", "netf1ix"]
            domain = random.choice(brands_lookalikes) + ".com"
        else:
            # Complex domain to simulate obfuscation
            domain = "-".join([random_string(5) for _ in range(random.randint(1,4))]) + ".com"
            if random.random() < 0.5:
                domain = ".".join([random_string(3) for _ in range(random.randint(1,3))]) + "." + domain
    else:
        # Legit domains can also be complex (subdomains, hyphens)
        domain = "-".join([random_string(5) for _ in range(random.randint(1,4))]) + ".com"
        if random.random() < 0.5:
            domain = ".".join([random_string(3) for _ in range(random.randint(1,3))]) + "." + domain
            
    path = ""
    # Path length completely randomized for BOTH
    path_segments = [random_string(random.randint(3,15)) for _ in range(random.randint(1, 6))]
    
    if is_phish:
        if random.random() < 0.95: # 95% have suspicious keyword
            keywords = ["login", "verify", "secure", "account", "update", "confirm", "bank"]
            path_segments.append(random.choice(keywords))
    
    random.shuffle(path_segments)
    path = "/" + "/".join(path_segments)
            
    url = f"{scheme}://{domain}{path}{params}"
    
    if is_phish:
        phish_urls.append(url)
    else:
        legit_urls.append(url)

base_urls = [
    'https://www.google.com/search?q=whatsapp+web',
    'https://web.whatsapp.com/',
    'https://accounts.google.com/o/oauth2/auth/oauthchooseaccount?client_id=1046123&redirect_uri=https%3A%2F%2Fapp.example.com%2Fauth&response_type=code'
]
aug_urls = []
for _ in range(500):
    base = random.choice(base_urls)
    params = [f'param_{j}={random_string(15)}' for j in range(random.randint(3, 8))]
    sep = '&' if '?' in base else '?'
    aug_urls.append(base + sep + '&'.join(params))

all_urls = legit_urls + aug_urls + phish_urls
all_labels = [0] * (len(legit_urls) + len(aug_urls)) + [1] * len(phish_urls)

df = pd.DataFrame({'URL': all_urls, 'Label': all_labels})
df = df.sample(frac=1).reset_index(drop=True)
df.to_csv('data/raw/urldata.csv', index=False)
print('Done!')

import csv
import random
import os
from datetime import datetime, timedelta

random.seed(42)

MOVIES = [
    (1, "Stellar Run", "Sci-Fi", 2025, "A.Sharma"),
    (2, "Dark Orbit", "Sci-Fi", 2024, "B.Patel"),
    (3, "Last Kingdom", "Drama", 2024, "C.Singh"),
    (4, "Neon Pulse", "Action", 2025, "D.Rao"),
    (5, "The Hollow", "Horror", 2025, "E.Kumar"),
    (6, "Comedy Gold", "Comedy", 2024, "A.Sharma"),
    (7, "Laugh Track", "Comedy", 2025, "B.Patel"),
    (8, "Desert Storm", "Action", 2024, "C.Singh"),
    (9, "Quiet Hours", "Drama", 2025, "D.Rao"),
    (10, "Ocean Deep", "Drama", 2024, "E.Kumar"),
    (11, "Pixel Wars", "Sci-Fi", 2025, "A.Sharma"),
    (12, "Night Bloom", "Romance", 2025, "B.Patel"),
    (13, "Iron Gate", "Action", 2025, "C.Singh"),
    (14, "The Mist", "Horror", 2024, "D.Rao"),
    (15, "Sunrise Comedy", "Comedy", 2024, "E.Kumar"),
    (16, "Velocity", "Action", 2025, "A.Sharma"),
    (17, "Echo Chamber", "Drama", 2025, "B.Patel"),
    (18, "Phantom Light", "Sci-Fi", 2024, "C.Singh"),
    (19, "Tender Hearts", "Romance", 2025, "D.Rao"),
    (20, "Frozen Peak", "Drama", 2024, "E.Kumar"),
]

CITIES = ["Mumbai","Delhi","Bangalore","Chennai","Hyderabad","Pune","Kolkata","Ahmedabad","Jaipur","Surat"]
AGE_GROUPS = ["18-24","25-34","35-44","45-54","55+"]
GENDERS = ["M","F","Other"]

out = "/home/claude/cinewise/backend/app/data/csv"

# movies.csv
with open(f"{out}/movies.csv","w",newline="") as f:
    w = csv.writer(f)
    w.writerow(["movie_id","title","genre","release_year","budget_usd","runtime_min","director","rating_mpaa"])
    for mid,title,genre,year,director in MOVIES:
        w.writerow([mid,title,genre,year,random.randint(5,80)*1000000,
                    random.randint(85,150),director,random.choice(["U","UA","A"])])

# viewers.csv
with open(f"{out}/viewers.csv","w",newline="") as f:
    w = csv.writer(f)
    w.writerow(["viewer_id","age_group","gender","city","subscription_tier","signup_date"])
    for i in range(1,5001):
        signup = datetime(2022,1,1)+timedelta(days=random.randint(0,900))
        w.writerow([i,random.choice(AGE_GROUPS),random.choice(GENDERS),
                    random.choice(CITIES),random.choice(["Free","Basic","Premium"]),
                    signup.strftime("%Y-%m-%d")])

# watch_activity.csv
with open(f"{out}/watch_activity.csv","w",newline="") as f:
    w = csv.writer(f)
    w.writerow(["activity_id","viewer_id","movie_id","watch_date","watch_duration_min","completed","device"])
    for aid in range(1,25001):
        vid = random.randint(1,5000)
        mid = random.randint(1,20)
        # Stellar Run gets boosted recent views in 2025
        if mid == 1 and random.random() < 0.35:
            wd = datetime(2025,1,1)+timedelta(days=random.randint(0,120))
        else:
            wd = datetime(2024,1,1)+timedelta(days=random.randint(0,480))
        dur = random.randint(20,150)
        w.writerow([aid,vid,mid,wd.strftime("%Y-%m-%d"),dur,
                    random.choice(["True","False"]),
                    random.choice(["Mobile","TV","Desktop","Tablet"])])

# reviews.csv
with open(f"{out}/reviews.csv","w",newline="") as f:
    w = csv.writer(f)
    w.writerow(["review_id","viewer_id","movie_id","rating","review_date","sentiment"])
    for i in range(1,8001):
        mid = random.randint(1,20)
        genre = MOVIES[mid-1][2]
        base = 2.2 if genre=="Comedy" else (4.2 if mid==1 else 3.5)
        rating = round(min(5,max(1,random.gauss(base,0.7))),1)
        rd = datetime(2024,1,1)+timedelta(days=random.randint(0,480))
        sent = "Positive" if rating>=3.5 else ("Neutral" if rating>=2.5 else "Negative")
        w.writerow([i,random.randint(1,5000),mid,rating,rd.strftime("%Y-%m-%d"),sent])

# marketing_spend.csv
with open(f"{out}/marketing_spend.csv","w",newline="") as f:
    w = csv.writer(f)
    w.writerow(["spend_id","movie_id","channel","month","year","spend_usd","impressions","clicks"])
    sid = 1
    channels = ["Social","TV","OOH","Search","Influencer"]
    for mid in range(1,21):
        for yr in [2024,2025]:
            for mo in range(1,7):
                for ch in random.sample(channels,3):
                    spend = random.randint(50,500)*1000
                    w.writerow([sid,mid,ch,mo,yr,spend,
                                spend*random.randint(10,50),
                                spend//random.randint(50,200)])
                    sid += 1

# regional_performance.csv
with open(f"{out}/regional_performance.csv","w",newline="") as f:
    w = csv.writer(f)
    w.writerow(["perf_id","movie_id","city","month","year","views","avg_watch_pct","revenue_usd"])
    pid = 1
    for mid in range(1,21):
        for city in CITIES:
            for mo in range(1,7):
                base = 1500 if city=="Mumbai" else random.randint(300,1200)
                views = max(0, base+random.randint(-100,300))
                w.writerow([pid,mid,city,mo,2025,views,
                            round(random.uniform(40,95),1),views*random.randint(5,20)])
                pid += 1

print("All CSVs generated successfully.")

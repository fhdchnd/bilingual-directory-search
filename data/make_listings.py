"""Generate data/listings.json. Every business here is fictional. Seeded, so the
output is identical on every run."""
import json, random
from pathlib import Path

random.seed(7)
WEEK = {d: ["09:00", "18:00"] for d in ["mon", "tue", "wed", "thu", "fri"]}
SAT = dict(WEEK, sat=["10:00", "15:00"])
EVE = {d: ["11:00", "21:30"] for d in ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]}

ROWS = [
 # id, en, hant, hans(None = derive by hand), category, languages, region, desc_en, desc_zh, hours, sponsored, n_jobs, mean, accepting
 ("L001", "Jade Bridge Dental", "玉橋牙科", "玉桥牙科", "dentist", ["mandarin", "english"], "northgate", "Family dentistry, cleanings and crowns.", "家庭牙科，洗牙及牙冠。", SAT, False, 41, 4.7, True),
 ("L002", "Pine Garden Dental", "松園牙科", "松园牙科", "dentist", ["cantonese", "english"], "northgate", "Children's dentistry and emergency visits.", "兒童牙科及急診。", WEEK, False, 18, 4.5, True),
 ("L003", "Morning Star Dental", "晨星牙醫診所", "晨星牙医诊所", "dentist", ["mandarin", "fuzhounese", "english"], "harbor_east", "Implants and orthodontics.", "植牙及矯正。", WEEK, True, 6, 4.1, True),
 ("L004", "Harbor Smile Dental", "港灣微笑牙科", "港湾微笑牙科", "dentist", ["english"], "harbor_east", "General dentistry, evening hours.", "一般牙科，晚間營業。", EVE, False, 25, 4.2, True),
 ("L005", "Riverside Family Dental", "河濱家庭牙科", "河滨家庭牙科", "dentist", ["mandarin", "english"], "riverside", "Cleanings, fillings and whitening.", "洗牙、補牙及美白。", WEEK, False, 2, 5.0, True),
 ("L006", "Bamboo Grove Law", "竹林律師事務所", "竹林律师事务所", "lawyer", ["mandarin", "english"], "northgate", "Business contracts and leases.", "商業合同及租約。", WEEK, False, 30, 4.4, True),
 ("L007", "North Wind Immigration Law", "北風移民律師", "北风移民律师", "immigration_lawyer", ["mandarin", "cantonese", "english"], "northgate", "Family visas, green cards and citizenship.", "家庭簽證、綠卡及入籍。", WEEK, False, 52, 4.8, True),
 ("L008", "Clear Path Immigration", "明路移民法律", "明路移民法律", "immigration_lawyer", ["mandarin", "english"], "west_hill", "Work visas and appeals.", "工作簽證及上訴。", WEEK, True, 9, 3.9, True),
 ("L009", "Golden Ledger CPA", "金簿會計師", "金簿会计师", "accountant", ["mandarin", "english"], "northgate", "Personal and small business tax returns.", "個人及小企業報稅。", SAT, False, 64, 4.6, True),
 ("L010", "Lucky Abacus Accounting", "福算會計", "福算会计", "accountant", ["cantonese", "english"], "riverside", "Bookkeeping and payroll.", "記帳及薪資。", WEEK, False, 12, 4.3, True),
 ("L011", "Silver River Tax", "銀河稅務", "银河税务", "accountant", ["mandarin", "taiwanese", "english"], "west_hill", "Tax filing for families and landlords.", "家庭及房東報稅。", WEEK, False, 20, 4.0, False),
 ("L012", "Red Lantern Realty", "紅燈籠地產", "红灯笼地产", "realtor", ["mandarin", "cantonese", "english"], "harbor_east", "Buying and selling homes.", "買賣房屋。", SAT, True, 15, 4.4, True),
 ("L013", "Peony Homes", "牡丹房地產", "牡丹房地产", "realtor", ["mandarin", "english"], "northgate", "First home buyers and rentals.", "首次置業及租房。", WEEK, False, 33, 4.6, True),
 ("L014", "Dragon Gate Dim Sum", "龍門茶樓", "龙门茶楼", "restaurant", ["cantonese", "mandarin", "english"], "northgate", "Dim sum and banquets.", "點心及宴會。", EVE, False, 120, 4.5, True),
 ("L015", "Sichuan Lantern Kitchen", "蜀燈廚房", "蜀灯厨房", "restaurant", ["mandarin", "english"], "riverside", "Sichuan noodles and hot pot.", "四川麵食及火鍋。", EVE, False, 80, 4.3, True),
 ("L016", "Steady Hands Plumbing", "穩手水管維修", "稳手水管维修", "home_repair", ["cantonese", "english"], "northgate", "Leaks, drains and water heaters.", "漏水、排水及熱水爐。", SAT, False, 27, 4.7, True),
 ("L017", "Great Wall Renovation", "長城裝修", "长城装修", "home_repair", ["mandarin", "english"], "harbor_east", "Kitchens, bathrooms and tiling.", "廚房、浴室及鋪磚。", WEEK, True, 10, 4.0, True),
 ("L018", "Eastside Handyman", "東區維修", "东区维修", "home_repair", ["english"], "harbor_east", "Small repairs and furniture assembly.", "小型維修及家具組裝。", WEEK, False, 44, 4.5, True),
 ("L019", "Phoenix Auto Care", "鳳凰汽車維修", "凤凰汽车维修", "auto", ["mandarin", "english"], "west_hill", "Brakes, tyres and inspections.", "剎車、輪胎及檢驗。", SAT, False, 38, 4.4, True),
 ("L020", "Ten Thousand Miles Auto", "萬里車行", "万里车行", "auto", ["cantonese", "english"], "riverside", "Repairs and used cars.", "修車及二手車。", WEEK, False, 5, 3.6, True),
 ("L021", "Spring Herb Acupuncture", "春草針灸中醫", "春草针灸中医", "acupuncture", ["mandarin", "english"], "northgate", "Acupuncture and herbal medicine.", "針灸及中藥。", WEEK, False, 22, 4.8, True),
 ("L022", "Willow Clinic TCM", "柳堂中醫推拿", "柳堂中医推拿", "acupuncture", ["cantonese", "english"], "harbor_east", "Tuina massage and acupuncture.", "推拿及針灸。", SAT, False, 14, 4.2, True),
 ("L023", "Bright Path Tutoring", "明道補習", "明道补习", "tutoring", ["mandarin", "english"], "west_hill", "Math, SAT and Chinese school.", "數學、SAT及中文學校。", EVE, False, 31, 4.6, True),
 ("L024", "Little Scholars Learning", "小學者輔導", "小学者辅导", "tutoring", ["cantonese", "mandarin", "english"], "riverside", "After school homework help.", "課後功課輔導。", WEEK, False, 8, 4.1, True),
 ("L025", "Harbor Light Dental", "港燈牙科", "港灯牙科", "dentist", ["cantonese", "mandarin", "english"], "harbor_east", "Gentle dentistry for anxious patients.", "溫和牙科，適合緊張的病人。", WEEK, False, 0, 0, True),
]


def jobs(n, mean):
    out = []
    for _ in range(n):
        r = min(5, max(1, round(random.gauss(mean, 0.6))))
        out.append({"rating": r})
    return out


data = []
for (lid, en, hant, hans, cat, langs, region, den, dzh, hours, sp, n, mean, acc) in ROWS:
    data.append({
        "id": lid, "names": {"en": en, "zh_hant": hant, "zh_hans": hans},
        "category": cat, "languages": langs, "region": region,
        "description": {"en": den, "zh_hant": dzh},
        "accepting_leads": acc, "open_hours": hours, "sponsored": sp,
        "confirmed_jobs": jobs(n, mean),
        "unconfirmed_reviews": [{"rating": 5}] * (12 if lid == "L005" else 0),
    })
Path(__file__).with_name("listings.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(data), "listings")

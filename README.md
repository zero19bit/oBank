<div align="center">

# O B A N K

**Banking, engineered from requirements to reality.**

سامانه بانکداری؛ از تحلیل خواسته‌ها تا پیاده‌سازی واقعی

![Python](https://img.shields.io/badge/Python-3.10%2B-14283F?style=for-the-badge&logo=python&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-Database-14283F?style=for-the-badge&logo=sqlite&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-Frontend-B89A60?style=for-the-badge&logo=javascript&logoColor=white)
![UML](https://img.shields.io/badge/UML-Software%20Engineering-B89A60?style=for-the-badge)

![Tests](https://img.shields.io/badge/Tests-9%20passed-238636?style=flat-square)
![Dependencies](https://img.shields.io/badge/Python%20dependencies-0-14283F?style=flat-square)
![Scope](https://img.shields.io/badge/Scope-Educational-B89A60?style=flat-square)

[English](#english) · [فارسی](#persian) · [Design Document](docs/OBank_Design.pdf) · [Quick Start](#quick-start)

</div>

---

<a id="english"></a>
## 01 / Overview

OBank is a full-stack educational banking management system that connects formal software engineering models to working software. Rather than stopping at UML diagrams or a static interface, it implements banking workflows through a Python HTTP backend, a persistent SQLite database, and a responsive Persian web interface.

The project demonstrates requirements analysis, scenario modeling, object-oriented analysis, transaction integrity and role-based authorization in a single locally runnable application.

### 02 / Capabilities

| Customer | Bank employee | Manager |
|---|---|---|
| Account overview | Customer registration | Transaction reports |
| Balance inquiry | Account opening | Account and balance oversight |
| Fund transfers | Cash deposits and withdrawals | Engineering documentation |
| Transaction history | Account administration within supported workflows | Operational monitoring |

**Engineering highlights:** password hashing, role and account-ownership checks, integer monetary amounts in IRR, atomic transactions, rollback on failure, and duplicate-request protection.

### 03 / Architecture

```mermaid
flowchart TD
    A[Customer / Employee / Manager] --> B[Web interface]
    B --> C[Python HTTP API]
    C --> D[Application controllers]
    D --> E[Account and Transaction domain logic]
    E --> F[(SQLite)]
    B --> G[Engineering documentation]
```

| Layer | Technology |
|---|---|
| Presentation | HTML, CSS, vanilla JavaScript |
| Application | Python standard-library HTTP server |
| Domain | Account and Transaction classes |
| Persistence | SQLite |
| Modeling | UML, ERD, CRC, Graphviz DOT and SVG |
| Testing | Python unittest |

### 04 / Software engineering portfolio

The project addresses Chapter 6 requirements modeling, including the three explicit exercises on page 38: two formal use cases, an activity and swimlane diagram, and identification of controller classes.

| Artifact | Reference |
|---|---|
| Complete design report, including CRC and formal use cases | [PDF](docs/OBank_Design.pdf) |
| Interactive-readable documentation | [HTML](docs/design.html) |
| Use case diagram | [SVG](docs/usecase.svg) |
| Activity diagram | [SVG](docs/activity.svg) |
| Swimlane diagram | [SVG](docs/swimlane.svg) |
| Entity relationship diagram | [SVG](docs/erd.svg) |
| Class diagram | [SVG](docs/classes.svg) |

<details>
<summary><b>Explore the activity diagram</b></summary>

![Transfer activity diagram](docs/activity.svg)

</details>

<details>
<summary><b>Explore the class model</b></summary>

![Class diagram](docs/classes.svg)

</details>

### 05 / From requirement to implementation

| Use case | Implementation | Verification |
|---|---|---|
| UC-01 — Fund transfer | TransactionController | Valid transfer, insufficient funds, ownership, replay and rollback tests |
| UC-02 — Account opening | AccountController | Account creation, invalid input, authorization and replay tests |

The five implemented controllers are `AuthController`, `CustomerController`, `AccountController`, `TransactionController` and `ReportController`. Analysis classes are conceptual models and do not necessarily map one-to-one to Python classes.

<a id="quick-start"></a>
### 06 / Quick start

Requires Python 3.10 or later. No pip installation or external service is required.

```bash
git clone https://github.com/zero19bit/OBank.git
cd OBank
python app.py
```

Open **http://127.0.0.1:8000**. On Windows, `py app.py` is an alternative. To change the port, run `python app.py --port 8080`.

The database and demonstration records are initialized automatically on first launch.

| Role | Username | Demo password |
|---|---|---|
| Customer | `customer` | `Demo12345` |
| Second customer | `sara` | `Demo12345` |
| Employee | `employee` | `Demo12345` |
| Manager | `manager` | `Demo12345` |

### 07 / Repository structure

```text
OBank/
├── app.py                 # HTTP API, controllers and domain logic
├── static/
│   ├── app.js             # Client-side behavior
│   └── style.css          # Interface styles
├── templates/
│   └── index.html         # Web entry point
├── docs/                  # Design report, UML, ERD and CRC
├── tests/
│   └── test_bank.py       # Automated banking tests
└── README.md
```

### 08 / API overview

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/session` | Current session |
| GET | `/api/summary` | Role-specific overview |
| POST | `/api/login` | Authentication |
| POST | `/api/logout` | End session |
| POST | `/api/transfer` | Transfer funds |
| POST | `/api/accounts` | Open account |
| POST | `/api/customers` | Register customer |
| POST | `/api/cash` | Deposit or withdraw funds |

### 09 / Quality assurance

```bash
python -m unittest discover -s tests -v
```

**Verified locally: 9 of 9 automated tests passed.** The suite covers authorization, invalid amounts, insufficient funds, inactive accounts, account creation, cash operations, duplicate requests and rollback. This is not a claim of full browser coverage or a production security audit.

### 10 / Roadmap & scope

- [x] Local full-stack banking simulator
- [x] Requirements modeling and engineering documentation
- [x] Transaction validation and automated tests
- [ ] Comprehensive browser end-to-end testing
- [ ] Production-grade session management, rate limiting and HTTPS
- [ ] Card and loan management modules
- [ ] Deployment hardening and expanded audit logging

> OBank is an educational simulator using fictional identities and funds. Default credentials are for local demonstrations only. It is not connected to real banking networks and must not be used for real financial operations. Do not commit generated databases containing personal data.

---

<a id="persian"></a>
<div dir="rtl" align="right">

## ۰۱ / معرفی پروژه

**OBank** یک سامانه آموزشی بانکداری Full Stack است که با هدف تبدیل مدل‌های تحلیلی مهندسی نرم‌افزار به یک نرم‌افزار عملیاتی توسعه یافته است. این پروژه صرفاً یک رابط گرافیکی یا مجموعه نمودار نیست؛ عملیات بانکی از طریق بک‌اند پایتون انجام می‌شوند و اطلاعات در پایگاه داده SQLite ذخیره می‌شوند.

### ۰۲ / امکانات

| نقش | امکانات |
|---|---|
| مشتری | مشاهده حساب و موجودی، انتقال وجه و تاریخچه تراکنش‌ها |
| کارمند بانک | ثبت مشتری، افتتاح حساب، واریز و برداشت وجه |
| مدیر بانک | مشاهده گزارش تراکنش‌ها و نظارت بر حساب‌ها |

از ویژگی‌های فنی پروژه می‌توان به هش رمز عبور، کنترل سطح دسترسی، بررسی مالکیت حساب، اعتبارسنجی مبلغ، تراکنش اتمیک، بازگردانی تغییرات هنگام خطا و جلوگیری از اجرای مجدد درخواست تکراری اشاره کرد. واحد پول سامانه ریال است.

### ۰۳ / معماری و فناوری‌ها

رابط کاربری با HTML، CSS و JavaScript، بک‌اند با کتابخانه استاندارد Python و ذخیره‌سازی با SQLite پیاده‌سازی شده است. کلاس‌های کنترلگر مسئول هماهنگی عملیات هستند و منطق حساب و تراکنش در لایه دامنه قرار دارد. برای اجرای محلی نیازی به نصب وابستگی خارجی نیست.

### ۰۴ / مستندات مهندسی نرم‌افزار

پروژه بر اساس فصل ششم درس مهندسی نرم‌افزار، با تمرکز بر مدل‌سازی خواسته‌ها، سناریوها، اطلاعات و کلاس‌های تحلیل تهیه شده است. هر سه تمرین صریح صفحه ۳۸ در مستند طراحی پوشش داده شده‌اند.

| مستند | مشاهده |
|---|---|
| گزارش جامع طراحی، دو Use Case رسمی و مدل CRC | [PDF](docs/OBank_Design.pdf) |
| نسخه تحت وب مستندات | [HTML](docs/design.html) |
| نمودار موارد کاربرد | [Use Case](docs/usecase.svg) |
| نمودار فعالیت | [Activity](docs/activity.svg) |
| نمودار بخش‌بندی | [Swimlane](docs/swimlane.svg) |
| مدل موجودیت ـ ارتباط | [ERD](docs/erd.svg) |
| نمودار کلاس‌ها | [Class Diagram](docs/classes.svg) |

### ۰۵ / ارتباط تحلیل و پیاده‌سازی

دو سناریوی رسمی پروژه، انتقال وجه و افتتاح حساب هستند. سناریوی انتقال وجه با کنترلگر تراکنش و سناریوی افتتاح حساب با کنترلگر حساب پیاده‌سازی شده‌اند. شرایط خطا نیز در آزمون‌های خودکار بررسی می‌شوند.

پنج کنترلگر واقعی پروژه عبارت‌اند از کنترلگر احراز هویت، مشتری، حساب، تراکنش و گزارش. کلاس‌های مدل تحلیلی الزاماً نگاشت یک‌به‌یک به کلاس‌های فیزیکی پایتون ندارند.

### ۰۶ / نصب و اجرا

پیش‌نیاز: پایتون نسخه ۳.۱۰ یا بالاتر. پس از دریافت مخزن، دستورهای زیر را اجرا کنید.

</div>

```bash
git clone https://github.com/zero19bit/OBank.git
cd OBank
python app.py
```

<div dir="rtl" align="right">

نشانی سامانه: <a href="http://127.0.0.1:8000">127.0.0.1:8000</a>. پایگاه داده در اولین اجرا به‌صورت خودکار ایجاد می‌شود.

| نقش | نام کاربری | رمز آزمایشی |
|---|---|---|
| مشتری | `customer` | `Demo12345` |
| مشتری دوم | `sara` | `Demo12345` |
| کارمند | `employee` | `Demo12345` |
| مدیر | `manager` | `Demo12345` |

### ۰۷ / سناریوی پیشنهادی ارائه

۱. ابتدا مستند طراحی و نمودار فعالیت انتقال وجه را نمایش دهید.

۲. با حساب مشتری وارد شوید و ۱۰۰۰ ریال به حساب `10010002` انتقال دهید.

۳. انتقال بیش از موجودی را امتحان کنید و عدم تغییر موجودی را نشان دهید.

۴. با حساب کارمند، مشتری جدید ثبت کنید و برای او حساب باز کنید.

۵. با حساب مدیر، گزارش عملیات را مشاهده کنید و کنترلگرهای مرتبط را در سورس نمایش دهید.

### ۰۸ / آزمون و کیفیت

برای اجرای آزمون‌های خودکار از دستور زیر استفاده کنید.

</div>

```bash
python -m unittest discover -s tests -v
```

<div dir="rtl" align="right">

در بررسی محلی، هر ۹ آزمون خودکار موفق بودند. آزمون کامل مرورگر و ممیزی امنیتی در سطح سامانه بانکی واقعی هنوز انجام نشده‌اند.

### ۰۹ / مسیر توسعه

نسخه فعلی شامل شبیه‌ساز عملیاتی، مستندات تحلیلی و آزمون‌های خودکار است. توسعه آینده می‌تواند شامل آزمون کامل مرورگر، مدیریت کارت و تسهیلات، بهبود مدیریت نشست‌ها، HTTPS، محدودسازی نرخ درخواست و ثبت رویدادهای پیشرفته باشد.

**توجه:** این پروژه برای آموزش و ارائه دانشگاهی ساخته شده است. اطلاعات و مبالغ ساختگی هستند و سامانه هیچ اتصال واقعی به شبکه بانکی ندارد. رمزهای پیش‌فرض فقط برای اجرای محلی هستند. پایگاه داده حاوی اطلاعات شخصی را در مخزن عمومی منتشر نکنید.

</div>

---

<div align="center">

### OBank · Oziro

**Designed with purpose. Built to demonstrate.**

[GitHub / zero19bit](https://github.com/zero19bit) · [Back to top](#o-b-a-n-k)

</div>

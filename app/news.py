"""
Daily Money News — finance, business and investment headlines from public RSS feeds.

Shows the headline, a short summary and a link to the publisher (standard
aggregator use; full articles are never copied). News is personalised by the
user's profession and state (both chosen from fixed lists on the profile page).

Parsing and matching are pure functions (unit tested); fetching and storage
use the database and run in a background thread so pages never wait on feeds.
"""
import html
import logging
import re
import threading
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
import xml.etree.ElementTree as ET

logger = logging.getLogger(__name__)

USER_AGENT = 'Mozilla/5.0 (compatible; MyWealthPilot/1.0; +https://mywealthpilot.in)'
REFRESH_MINUTES = 30
KEEP_DAYS = 7
SUMMARY_CHARS = 280

ET_RSS = 'https://economictimes.indiatimes.com'
TOI_CITY = 'https://timesofindia.indiatimes.com/rssfeeds/{}.cms'
HINDU_STATE = 'https://www.thehindu.com/news/national/{}/feeder/default.rss'

# (feed id, display name, url, scope, topic, states)
#   scope: international | national | government | state
#   topic: optional profession topic the whole feed belongs to
#   states: states a 'state' feed covers (its items are filtered to finance news)
FEEDS = [
    ('bbc', 'BBC Business', 'https://feeds.bbci.co.uk/news/business/rss.xml', 'international', None, ()),
    ('cnbc', 'CNBC World', 'https://www.cnbc.com/id/100727362/device/rss/rss.html', 'international', None, ()),
    ('et_intl', 'Economic Times', ET_RSS + '/news/international/business/rssfeeds/20989204.cms', 'international', None, ()),

    ('et_economy', 'Economic Times', ET_RSS + '/news/economy/rssfeeds/1373380680.cms', 'national', None, ()),
    ('et_markets', 'Economic Times', ET_RSS + '/markets/rssfeeds/1977021501.cms', 'national', None, ()),
    ('et_wealth', 'Economic Times', ET_RSS + '/wealth/rssfeeds/837555174.cms', 'national', None, ()),
    ('mint_money', 'Mint', 'https://www.livemint.com/rss/money', 'national', None, ()),
    ('mint_markets', 'Mint', 'https://www.livemint.com/rss/markets', 'national', None, ()),
    ('mint_economy', 'Mint', 'https://www.livemint.com/rss/economy', 'national', None, ()),
    ('hindu_business', 'The Hindu', 'https://www.thehindu.com/business/feeder/default.rss', 'national', None, ()),
    ('hindu_economy', 'The Hindu', 'https://www.thehindu.com/business/Economy/feeder/default.rss', 'national', None, ()),
    ('businessline', 'BusinessLine', 'https://www.thehindubusinessline.com/feeder/default.rss', 'national', None, ()),
    ('et_tech', 'Economic Times', ET_RSS + '/tech/rssfeeds/13357270.cms', 'national', 'tech', ()),
    ('et_health', 'ET HealthWorld', 'https://health.economictimes.indiatimes.com/rss/topstories', 'national', 'health', ()),
    ('et_agri', 'Economic Times', ET_RSS + '/news/economy/agriculture/rssfeeds/1202099874.cms', 'national', 'agri', ()),
    ('hindu_agri', 'The Hindu', 'https://www.thehindu.com/business/agri-business/feeder/default.rss', 'national', 'agri', ()),
    ('et_smallbiz', 'Economic Times', ET_RSS + '/small-biz/rssfeeds/5575607.cms', 'national', 'smallbiz', ()),
    ('et_jobs', 'Economic Times', ET_RSS + '/jobs/rssfeeds/107115.cms', 'national', 'jobs', ()),

    ('rbi', 'RBI', 'https://www.rbi.org.in/pressreleases_rss.xml', 'government', None, ()),
    ('sebi', 'SEBI', 'https://www.sebi.gov.in/sebirss.xml', 'government', None, ()),

    ('hindu_tn', 'The Hindu', HINDU_STATE.format('tamil-nadu'), 'state', None, ('Tamil Nadu', 'Puducherry')),
    ('hindu_kerala', 'The Hindu', HINDU_STATE.format('kerala'), 'state', None, ('Kerala',)),
    ('hindu_karnataka', 'The Hindu', HINDU_STATE.format('karnataka'), 'state', None, ('Karnataka',)),
    ('hindu_ap', 'The Hindu', HINDU_STATE.format('andhra-pradesh'), 'state', None, ('Andhra Pradesh',)),
    ('hindu_telangana', 'The Hindu', HINDU_STATE.format('telangana'), 'state', None, ('Telangana',)),
    ('hindu_other', 'The Hindu', HINDU_STATE.format('other-states'), 'state', None, ()),  # matched by state name
    ('toi_chennai', 'Times of India', TOI_CITY.format('2950623'), 'state', None, ('Tamil Nadu',)),
    ('toi_tvm', 'Times of India', TOI_CITY.format('878156304'), 'state', None, ('Kerala',)),
    ('toi_bengaluru', 'Times of India', TOI_CITY.format('-2128833038'), 'state', None, ('Karnataka',)),
    ('toi_hyderabad', 'Times of India', TOI_CITY.format('-2128816011'), 'state', None, ('Telangana',)),
    ('toi_mumbai', 'Times of India', TOI_CITY.format('-2128838597'), 'state', None, ('Maharashtra',)),
    ('toi_pune', 'Times of India', TOI_CITY.format('-2128821991'), 'state', None, ('Maharashtra',)),
    ('toi_delhi', 'Times of India', TOI_CITY.format('-2128839596'), 'state', None, ('Delhi',)),
    ('toi_kolkata', 'Times of India', TOI_CITY.format('-2128830821'), 'state', None, ('West Bengal',)),
    ('toi_ahmedabad', 'Times of India', TOI_CITY.format('-2128821153'), 'state', None, ('Gujarat',)),
    ('toi_lucknow', 'Times of India', TOI_CITY.format('-2128819658'), 'state', None, ('Uttar Pradesh',)),
    ('toi_jaipur', 'Times of India', TOI_CITY.format('3012544'), 'state', None, ('Rajasthan',)),
    ('toi_chandigarh', 'Times of India', TOI_CITY.format('-2128816762'), 'state', None,
     ('Punjab', 'Haryana', 'Chandigarh', 'Himachal Pradesh')),
    ('toi_patna', 'Times of India', TOI_CITY.format('-2128817995'), 'state', None, ('Bihar',)),
    ('toi_guwahati', 'Times of India', TOI_CITY.format('4118215'), 'state', None, ('Assam',)),
    ('toi_bhubaneswar', 'Times of India', TOI_CITY.format('4118235'), 'state', None, ('Odisha',)),
    ('toi_ranchi', 'Times of India', TOI_CITY.format('4118245'), 'state', None, ('Jharkhand',)),
    ('toi_goa', 'Times of India', TOI_CITY.format('3012535'), 'state', None, ('Goa',)),
]
FEEDS_BY_ID = {f[0]: f for f in FEEDS}

# Keywords: ALL-CAPS acronyms match case-sensitively (so 'IT' never matches 'it');
# everything else matches case-insensitively on word boundaries.
FINANCE_KEYWORDS = [
    'budget', 'tax', 'GST', 'bank', 'loan', 'RBI', 'SEBI', 'price', 'prices', 'interest rate', 'scheme',
    'subsidy', 'crore', 'lakh', 'investment', 'investor', 'market', 'industry', 'industrial', 'MSME',
    'farmer', 'farmers', 'salary', 'salaries', 'pension', 'insurance', 'gold', 'fuel', 'petrol', 'diesel',
    'inflation', 'jobs', 'employment', 'startup', 'export', 'exports', 'economy', 'economic', 'fund',
    'funds', 'finance', 'financial', 'business', 'trade', 'traders', 'tariff', 'fare', 'fares',
    'property', 'stamp duty', 'wages', 'DA', 'welfare', 'scam', 'fraud', 'credit', 'debt', 'IPO', 'shares',
]

PROFESSION_TOPICS = {
    'IT/Software': ('tech', ['IT', 'AI', 'software', 'tech', 'technology', 'startup', 'layoffs', 'layoff',
                             'hiring', 'H-1B', 'ESOP', 'GCC', 'Infosys', 'TCS', 'Wipro', 'HCLTech', 'semiconductor']),
    'Doctor/Healthcare': ('health', ['health', 'healthcare', 'hospital', 'hospitals', 'pharma', 'medical',
                                     'doctor', 'doctors', 'NEET', 'Ayushman', 'drug', 'medicine', 'medicines']),
    'Teacher/Education': (None, ['education', 'school', 'schools', 'teacher', 'teachers', 'university', 'UGC',
                                 'pay commission', 'DA', 'dearness allowance', 'NEP', 'scholarship', 'fees']),
    'Engineer': (None, ['infrastructure', 'manufacturing', 'construction', 'engineering', 'EV', 'semiconductor',
                        'capex', 'railways', 'power', 'auto', 'steel', 'cement']),
    'Business Owner': ('smallbiz', ['MSME', 'GST', 'small business', 'business', 'retail', 'trade', 'export',
                                    'exports', 'credit', 'loan', 'Mudra', 'startup', 'e-commerce', 'tariff']),
    'Farmer/Agriculture': ('agri', ['farmer', 'farmers', 'crop', 'crops', 'monsoon', 'MSP', 'kharif', 'rabi',
                                    'fertiliser', 'fertilizer', 'mandi', 'PM-KISAN', 'agri', 'agriculture',
                                    'wheat', 'rice', 'paddy', 'cotton', 'sugarcane', 'irrigation', 'El Niño']),
    'Government Employee': (None, ['DA', 'dearness allowance', 'pay commission', 'pension', 'NPS', 'UPS',
                                   'government employees', 'central government', 'GPF', 'CGHS']),
    'Banking/Finance': (None, ['RBI', 'SEBI', 'bank', 'banks', 'NBFC', 'repo', 'credit', 'deposit', 'deposits',
                               'liquidity', 'bond', 'bonds', 'IRDAI', 'mutual fund', 'fintech', 'UPI']),
    'Law/Legal': (None, ['court', 'Supreme Court', 'High Court', 'tribunal', 'NCLT', 'law', 'legal', 'regulation',
                         'insolvency', 'IBC', 'compliance', 'bill']),
    'Chartered Accountant': (None, ['tax', 'GST', 'ITR', 'TDS', 'audit', 'income tax', 'CBDT', 'ICAI', 'Income Tax Act',
                                    'compliance', 'accounting', 'NCLT', 'insolvency']),
    'Artisan/Craftsman': ('smallbiz', ['handicraft', 'handloom', 'artisan', 'artisans', 'craft', 'Vishwakarma',
                                       'MSME', 'Mudra', 'khadi', 'weavers', 'export']),
    'Freelancer': ('jobs', ['freelance', 'freelancer', 'gig', 'gig workers', 'TDS', 'GST', 'advance tax',
                            'remote', 'creator', 'hiring']),
    'Student': ('jobs', ['jobs', 'hiring', 'education loan', 'scholarship', 'internship', 'exam', 'campus',
                         'placement', 'NEET', 'JEE', 'UPSC', 'freshers']),
    'Home Maker': (None, ['prices', 'inflation', 'LPG', 'cooking gas', 'vegetable', 'onion', 'tomato', 'gold',
                          'savings', 'post office', 'Sukanya', 'FD', 'scheme for women', 'women']),
    'Retired': (None, ['pension', 'pensioners', 'senior citizen', 'senior citizens', 'SCSS', 'FD', 'fixed deposit',
                       'EPF', 'annuity', 'health insurance', 'interest rate', 'small savings']),
}


def _keyword_regex(keywords):
    parts = []
    for k in keywords:
        word = re.escape(k)
        parts.append(f'(?-i:\\b{word}\\b)' if k.isupper() else f'\\b{word}\\b')
    return re.compile('|'.join(parts), re.IGNORECASE)


FINANCE_RE = _keyword_regex(FINANCE_KEYWORDS)
PROFESSION_RE = {p: _keyword_regex(kw) for p, (_, kw) in PROFESSION_TOPICS.items()}


def is_finance_news(text):
    return bool(FINANCE_RE.search(text or ''))


def _score(regex, article):
    """Keyword hits, with headline hits counting double."""
    return 2 * len(regex.findall(article.get('title', ''))) + len(regex.findall(article.get('summary', '')))


def profession_score(article, profession):
    """How relevant an article is to a profession (0 = not relevant).

    Keyword hits score; an article from the profession's topic feed gets a small
    bonus, so on-topic stories with real keyword matches rank above loosely
    related ones from the same feed.
    """
    if profession not in PROFESSION_TOPICS:
        return 0
    topic, _ = PROFESSION_TOPICS[profession]
    bonus = 1 if topic and article.get('topic') == topic else 0
    return _score(PROFESSION_RE[profession], article) + bonus


def matches_profession(article, profession):
    """True if an article (dict with title, summary, topic) is relevant to a profession."""
    return profession_score(article, profession) > 0


def matches_state(article, state):
    """True if a state-scope article belongs to the user's state."""
    if not state:
        return False
    feed = FEEDS_BY_ID.get(article.get('feed_id'))
    if article.get('scope') == 'state' and feed and state in feed[5]:
        return True
    # Otherwise the story must name the state (other-states feed, or national news about it)
    return re.search(rf'\b{re.escape(state)}\b', f"{article.get('title', '')} {article.get('summary', '')}") is not None


# ── Parsing ───────────────────────────────────────────────────────────

ATOM = '{http://www.w3.org/2005/Atom}'


def _clean(text):
    text = html.unescape(re.sub(r'<[^>]+>', ' ', text or ''))
    return re.sub(r'\s+', ' ', text).strip()


def _parse_date(value):
    if not value:
        return None
    value = value.strip()
    try:
        d = parsedate_to_datetime(value)
    except (TypeError, ValueError, IndexError):
        d = None
    if d is None:
        for fmt in ('%Y-%m-%dT%H:%M:%S%z', '%Y-%m-%dT%H:%M:%SZ', '%d %b, %Y %z', '%d %b, %Y'):
            try:
                d = datetime.strptime(value, fmt)
                break
            except ValueError:
                continue
    if d is None:
        return None
    if d.tzinfo is None:
        d = d.replace(tzinfo=timezone(timedelta(hours=5, minutes=30)))  # Indian feeds without zone are IST
    return d.astimezone(timezone.utc)


def parse_feed(content, feed):
    """Parse RSS 2.0 / Atom bytes into article dicts for the given FEEDS entry."""
    feed_id, source, _, scope, topic, states = feed
    try:
        root = ET.fromstring(content)
    except ET.ParseError:
        return []
    articles = []
    for item in root.iter():
        if item.tag not in ('item', ATOM + 'entry'):
            continue
        title = _clean(item.findtext('title') or item.findtext(ATOM + 'title'))
        link = (item.findtext('link') or '').strip()
        if not link:
            link_el = item.find(ATOM + 'link')
            link = link_el.get('href', '') if link_el is not None else ''
        if not title or not link.startswith(('http://', 'https://')):
            continue
        summary = _clean(item.findtext('description') or item.findtext(ATOM + 'summary') or '')
        if len(summary) > SUMMARY_CHARS:
            summary = summary[:SUMMARY_CHARS].rsplit(' ', 1)[0] + '…'
        published = _parse_date(item.findtext('pubDate') or item.findtext(ATOM + 'updated')
                                or item.findtext(ATOM + 'published'))
        article = {
            'feed_id': feed_id, 'source': source, 'scope': scope, 'topic': topic,
            'title': title[:500], 'summary': summary, 'link': link[:1000], 'published_at': published,
        }
        # City/state feeds carry all local news; keep only money-related stories.
        if scope == 'state' and not is_finance_news(f'{title} {summary}'):
            continue
        articles.append(article)
    return articles


# ── Fetching & storage ────────────────────────────────────────────────

_refresh_lock = threading.Lock()


def _fetch_one(feed):
    import requests
    try:
        r = requests.get(feed[2], timeout=12, headers={'User-Agent': USER_AGENT})
        r.raise_for_status()
        return parse_feed(r.content, feed)
    except Exception as e:
        logger.warning(f'News feed {feed[0]} failed: {e}')
        return []


def refresh_news():
    """Fetch all feeds and store new articles. Returns the number of new articles."""
    from concurrent.futures import ThreadPoolExecutor
    from sqlalchemy.exc import IntegrityError
    from .models import db, NewsArticle

    with ThreadPoolExecutor(max_workers=8) as ex:
        results = list(ex.map(_fetch_one, FEEDS))
    now = datetime.now(timezone.utc)
    cutoff = now - timedelta(days=KEEP_DAYS)

    incoming = {}
    for articles in results:
        for a in articles:
            published = a['published_at'] or now
            if published < cutoff or published > now + timedelta(hours=1):
                continue
            incoming.setdefault(a['link'], dict(a, published_at=published))

    existing = set()
    links = list(incoming)
    for i in range(0, len(links), 500):
        existing |= {l for (l,) in db.session.query(NewsArticle.link).filter(NewsArticle.link.in_(links[i:i + 500]))}

    added = 0
    for link, a in incoming.items():
        if link in existing:
            continue
        db.session.add(NewsArticle(
            link=link, title=a['title'], summary=a['summary'], source=a['source'], feed_id=a['feed_id'],
            scope=a['scope'], topic=a['topic'], published_at=a['published_at'].replace(tzinfo=None),
            fetched_at=now.replace(tzinfo=None)))
        added += 1
    NewsArticle.query.filter(NewsArticle.published_at < cutoff.replace(tzinfo=None)).delete()
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()  # another worker stored the same articles first
        added = 0
    # Record the refresh even when nothing new arrived
    from .models import RateSnapshot
    snap = RateSnapshot.query.filter_by(source='news_refresh').first() or RateSnapshot(source='news_refresh', data='{}')
    snap.data = f'{{"added": {added}}}'
    snap.saved_at = now.replace(tzinfo=None)
    db.session.add(snap)
    db.session.commit()
    logger.info(f'News refresh: {added} new articles')
    return added


def ensure_fresh(app, wait_if_empty=True):
    """Refresh feeds in the background when stale.

    With wait_if_empty, block only when there is no news stored at all (first
    ever visit), so the page has something to show.
    """
    from .models import NewsArticle, RateSnapshot
    snap = RateSnapshot.query.filter_by(source='news_refresh').first()
    last = snap.saved_at if snap else None
    if last and datetime.now(timezone.utc).replace(tzinfo=None) - last < timedelta(minutes=REFRESH_MINUTES):
        return
    if wait_if_empty and not NewsArticle.query.first():
        with _refresh_lock:
            if not NewsArticle.query.first():
                refresh_news()
        return
    if not _refresh_lock.acquire(blocking=False):
        return  # a refresh is already running in this process

    def _worker():
        try:
            with app.app_context():
                refresh_news()
        except Exception as e:
            logger.error(f'Background news refresh failed: {e}')
        finally:
            _refresh_lock.release()

    threading.Thread(target=_worker, daemon=True).start()


# ── Selecting news for a user ─────────────────────────────────────────

def _as_dict(a):
    return {'id': a.id, 'title': a.title, 'summary': a.summary, 'link': a.link, 'source': a.source,
            'feed_id': a.feed_id, 'scope': a.scope, 'topic': a.topic, 'published_at': a.published_at}


def news_for_user(profession=None, state=None, hours=48, per_section=10, state_hours=24 * KEEP_DAYS):
    """Sections of recent articles for a user: for_you, state, national, government, international.

    State news looks back further (default: everything kept) because many
    states only get a few money stories a week.
    """
    from .models import NewsArticle
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    since = now - timedelta(hours=hours)
    state_since = now - timedelta(hours=max(hours, state_hours))
    rows = [_as_dict(a) for a in NewsArticle.query.filter(NewsArticle.published_at >= state_since)
            .order_by(NewsArticle.published_at.desc()).limit(3000)]
    recent = [a for a in rows if a['published_at'] >= since]

    shown, seen_titles = set(), set()

    def pick(candidates, pred, limit=per_section, score=None):
        matches = [a for a in candidates if pred(a)]
        if score:
            # Strong matches first (capped so recency still matters), newest first within a band
            matches.sort(key=lambda a: (min(score(a), 4), a['published_at']), reverse=True)
        out = []
        for a in matches:
            key = a['title'].lower()
            if a['link'] in shown or key in seen_titles:
                continue
            out.append(a)
            shown.add(a['link'])
            seen_titles.add(key)
            if len(out) >= limit:
                break
        return out

    sections = {}
    sections['for_you'] = pick(recent, lambda a: a['scope'] != 'state' and matches_profession(a, profession),
                               score=lambda a: profession_score(a, profession)) \
        if profession in PROFESSION_TOPICS else []
    sections['state'] = pick(rows, lambda a: a['scope'] in ('state', 'national') and matches_state(a, state),
                             score=lambda a: _score(FINANCE_RE, a)) if state else []
    sections['national'] = pick(recent, lambda a: a['scope'] == 'national' and not a['topic'])
    sections['government'] = pick(recent, lambda a: a['scope'] == 'government', 8)
    sections['international'] = pick(recent, lambda a: a['scope'] == 'international')
    return sections


def digest_headlines(profession=None, state=None, count=3):
    """Top headlines for the daily digest: profession first, then state, then national."""
    s = news_for_user(profession, state, hours=24, per_section=count, state_hours=24)
    return (s['for_you'] + s['state'] + s['national'] + s['government'])[:count]

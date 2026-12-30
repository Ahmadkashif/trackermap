"""Write src/trackermap/owners.json. Every owner was confirmed on 2026-12-31 on the company's own page, linked here.

name | job | domains seen on that page | words that count as naming it (exact capitals) | ids in WhoTracks.me | page
"""
import json
from pathlib import Path

ROWS = """
Google|ads and analytics|google-analytics.com googletagmanager.com doubleclick.net googlesyndication.com google.com|Google;YouTube;Youtube;DoubleClick;Doubleclick;AdSense;AdMob|google_tag google_analytics doubleclick google google_syndication google_adservices google_signals youtube|https://developers.google.com/tag-platform/security/guides/csp
Google|site parts|googleapis.com gstatic.com|Google;reCAPTCHA|gstatic google_fonts googleapis.com google_accounts google_maps google_recaptcha google_play_services google_users google_photos google_csp|https://developers.google.com/tag-platform/security/guides/csp
Meta (Facebook)|ads and analytics|facebook.net facebook.com|Facebook;Instagram;Meta Platforms;Meta Pixel;Meta;WhatsApp|facebook facebook_cdn facebook_graph|https://developers.facebook.com/docs/meta-pixel/get-started
Microsoft|ads and analytics|clarity.ms bing.com|Microsoft;Bing|bing_ads microsoft_clarity|https://learn.microsoft.com/en-us/clarity/setup-and-installation/clarity-csp
LinkedIn (Microsoft)|ads and analytics|licdn.com linkedin.com|LinkedIn;Linkedin|linkedin_ads linkedin_analytics|https://www.linkedin.com/legal/privacy-policy
Amazon|site parts|cloudfront.net|Amazon;AWS;CloudFront|amazon_web_services amazon_cloudfront amazon_cdn|https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Introduction.html
Amazon|ads and analytics|amazon.com|Amazon|amazon_adsystem amazon_metrics|https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Introduction.html
Adobe|ads and analytics|demdex.net omtrdc.net adobedtm.com everesttech.net|Adobe;Omniture;Marketo|adobe_audience_manager adobe_experience_cloud adobe_dynamic_tag_management marketo|https://experienceleague.adobe.com/en/docs/id-service/using/reference/csp
Cloudflare|site parts|cloudflare.com|Cloudflare;CloudFlare|cloudflare cloudflare_insights|https://developers.cloudflare.com/web-analytics/about/
OneTrust|cookie banner|onetrust.com cookielaw.org|OneTrust;Onetrust|onetrust|https://developer.onetrust.com/onetrust/docs/content-security-policy
Sentry|error reports|sentry.io sentry-cdn.com|Sentry;Functional Software|sentry|https://docs.sentry.io/platforms/javascript/install/loader/
Datadog|error reports|datadoghq.com|Datadog;DataDog|datadog|https://docs.datadoghq.com/real_user_monitoring/guide/proxy-rum-data/
New Relic|error reports|newrelic.com nr-data.net|New Relic;NewRelic|new_relic|https://docs.newrelic.com/docs/new-relic-solutions/get-started/networks/
Bugsnag (SmartBear)|error reports|bugsnag.com|Bugsnag;BugSnag;SmartBear|bugsnag|https://docs.bugsnag.com/platforms/javascript/
Akamai|error reports|go-mpulse.net|Akamai;mPulse|soasta_mpulse akamai_technologies|https://techdocs.akamai.com/mpulse/docs/welcome-to-mpulse
Criteo|ads and analytics|criteo.com|Criteo;CRITEO;Critéo|criteo|https://www.criteo.com/privacy/
The Trade Desk|ads and analytics|adsrvr.org thetradedesk.com|Trade Desk;TradeDesk;TheTradeDesk|tradedesk|https://www.thetradedesk.com/legal/privacy
Reddit|ads and analytics|redditstatic.com|Reddit|reddit_ads|https://business.reddithelp.com/s/article/reddit-pixel
TikTok|ads and analytics|tiktok.com|TikTok;Tiktok|tiktok_analytics|https://ads.tiktok.com/help/article/get-started-pixel
Pinterest|ads and analytics|pinterest.com pinimg.com|Pinterest|pinterest|https://developers.pinterest.com/docs/track-conversions/pinterest-tag/
Snap|ads and analytics|snapchat.com|Snapchat;Snap Inc;SnapChat|snapchat|https://developers.snap.com/api/marketing-api/Conversions-API/Introduction
Stripe|payments|stripe.com|Stripe|stripe.com|https://docs.stripe.com/security/guide
Qualtrics|ads and analytics|qualtrics.com|Qualtrics|qualtrics|https://www.qualtrics.com/privacy-statement/
Outbrain|ads and analytics|outbrain.com|Outbrain|outbrain|https://www.outbrain.com/privacy/
Teads|ads and analytics|teads.tv|Teads|teads|https://www.teads.com/privacy-policy/
Taboola|ads and analytics|taboola.com|Taboola|taboola|https://www.taboola.com/policies/privacy-policy
Index Exchange|ads and analytics|indexexchange.com|Index Exchange|index_exchange|https://www.indexexchange.com/privacy/
Magnite (Rubicon)|ads and analytics|rubiconproject.com magnite.com|Magnite;Rubicon|rubicon|https://www.magnite.com/legal/platform-privacy-policy/
OpenX|ads and analytics|openx.net openx.com|OpenX;Openx|openx|https://www.openx.com/privacy-center/ad-exchange-privacy-policy/
LiveRamp|ads and analytics|liveramp.com|LiveRamp;Liveramp|liveramp|https://liveramp.com/privacy/service-privacy-policy/
TripleLift|ads and analytics|triplelift.com|TripleLift;Triplelift|triplelift|https://triplelift.com/privacy
RTB House|ads and analytics|creativecdn.com|RTB House|rtb_house|https://www.rtbhouse.com/privacy-center/services-privacy-policy
Equativ|ads and analytics|smartadserver.com|Equativ;Smart AdServer;Smart Adserver;Smartadserver|smart_adserver|https://equativ.com/end-users-privacy-policy/
Optimizely|ads and analytics|optimizely.com|Optimizely|optimizely|https://docs.developers.optimizely.com/web-experimentation/docs/content-security-policy
Braze|ads and analytics|braze.com appboycdn.com|Braze;Appboy|braze|https://www.braze.com/docs/developer_guide/platforms/web/content_security_policy
Contentsquare|ads and analytics|contentsquare.net|Contentsquare;ContentSquare;Hotjar|contentsquare.net|https://docs.contentsquare.com/en/web/content-security-policy/
Quantum Metric|ads and analytics|quantummetric.com|Quantum Metric;QuantumMetric|quantum_metric|https://www.quantummetric.com/legal/privacy-policy
Amplitude|ads and analytics|amplitude.com|Amplitude|amplitude|https://amplitude.com/privacy
Pendo|ads and analytics|pendo.io|Pendo;pendo.io|pendo.io|https://support.pendo.io/hc/en-us/articles/360032209131-Content-Security-Policy-CSP
Chartbeat|ads and analytics|chartbeat.com|Chartbeat;ChartBeat|chartbeat|https://chartbeat.com/privacy/
Comscore|ads and analytics|scorecardresearch.com|Comscore;comScore;ComScore;Scorecard Research;ScorecardResearch|scorecard_research_beacon|https://www.scorecardresearch.com/privacy.aspx
Automattic (Gravatar)|site parts|gravatar.com|Gravatar;Automattic|gravatar|https://automattic.com/privacy/
hCaptcha|site parts|hcaptcha.com|hCaptcha;Intuition Machines|hcaptcha|https://docs.hcaptcha.com/
jsDelivr|site parts|jsdelivr.net|jsDelivr|jsdelivr|https://www.jsdelivr.com/terms/privacy-policy-jsdelivr-net
"""
out = []
for line in ROWS.strip().splitlines():
    name, job, domains, words, ids, page = line.split("|")
    out.append({"owner": name, "job": job, "domains": domains.split(), "words": words.split(";"), "ids": ids.split(), "page": page, "checked": "2026-12-31"})
Path(__file__).resolve().parent.parent.joinpath("src/trackermap/owners.json").write_text(json.dumps(out, indent=1) + "\n")
print(len(out), "rows,", sum(len(o["domains"]) for o in out), "domains")

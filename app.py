"""
INSTANT SEO AUDITOR - Deployable Version
Works on Render.com, Railway, Heroku, or any cloud platform
"""

from flask import Flask, render_template_string, request, jsonify
import requests
from bs4 import BeautifulSoup
import re
import time
from urllib.parse import urlparse, urljoin
from datetime import datetime
import os

app = Flask(__name__)

# ============ AUDIT ENGINE ============

class CompleteSEOAuditor:
    def __init__(self, url):
        self.original_url = url
        self.url = url if url.startswith("http") else f"https://{url}"
        self.domain = urlparse(self.url).netloc
        self.soup = None
        self.response = None
        self.load_time = 0
        self.all_issues = []
        self.scores = {}

    def run_full_audit(self):
        print(f"Analyzing: {self.url}")

        if not self._fetch_website():
            return {"error": "Could not fetch website"}

        self._audit_performance()
        self._audit_onpage_seo()
        self._audit_technical()
        self._audit_security()
        self._audit_mobile()
        self._audit_content()
        self._audit_accessibility()
        self._audit_social()

        self._calculate_scores()
        self._generate_fixes()

        return self._build_report()

    def _fetch_website(self):
        try:
            start = time.time()
            self.response = requests.get(
                self.url, 
                timeout=20, 
                headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
            )
            self.load_time = round(time.time() - start, 2)
            self.soup = BeautifulSoup(self.response.text, "html.parser")
            return True
        except Exception as e:
            self.all_issues.append({
                "type": "critical",
                "category": "Connectivity",
                "title": "Website Unreachable",
                "description": f"Could not fetch the website: {str(e)}",
                "impact": "HIGH",
                "fix": "Check if the website is online and accessible.",
                "difficulty": "Easy"
            })
            return False

    def _add_issue(self, category, severity, title, description, impact, fix, difficulty="Easy"):
        self.all_issues.append({
            "category": category,
            "severity": severity,
            "title": title,
            "description": description,
            "impact": impact,
            "fix": fix,
            "difficulty": difficulty,
            "fixed": False
        })

    def _audit_performance(self):
        html_size = len(self.response.text)

        if self.load_time > 5:
            self._add_issue(
                "Performance", "critical",
                f"Extremely Slow Load Time ({self.load_time}s)",
                f"Your website takes {self.load_time} seconds to load. 53% of visitors leave after 3 seconds.",
                "HIGH",
                "Enable compression (Gzip/Brotli), optimize images (WebP/AVIF), use a CDN, and implement caching.",
                "Medium"
            )
        elif self.load_time > 3:
            self._add_issue(
                "Performance", "warning",
                f"Slow Load Time ({self.load_time}s)",
                f"Load time is {self.load_time}s. Google recommends under 2.5s for LCP.",
                "MEDIUM",
                "Compress images, minify CSS/JS, enable browser caching, and consider lazy loading.",
                "Easy"
            )

        if html_size > 500000:
            self._add_issue(
                "Performance", "warning",
                f"Large HTML Size ({html_size/1024:.0f} KB)",
                "The HTML document itself is very large, which slows initial parsing.",
                "MEDIUM",
                "Remove inline CSS/JS, use external files, and reduce DOM complexity.",
                "Medium"
            )

        images = self.soup.find_all("img")
        unoptimized = 0
        missing_dimensions = 0
        for img in images:
            src = img.get("src", "")
            if src and not any(ext in src.lower() for ext in [".webp", ".avif"]):
                unoptimized += 1
            if not img.get("width") or not img.get("height"):
                missing_dimensions += 1

        if unoptimized > 5:
            self._add_issue(
                "Performance", "warning",
                f"{unoptimized} Images Not in Modern Format",
                f"Found {unoptimized} images not using WebP or AVIF format. Modern formats reduce file size by 25-35%.",
                "MEDIUM",
                "Convert images to WebP or AVIF. Use tools like Squoosh, ImageMagick, or plugins (Imagify, ShortPixel).",
                "Easy"
            )

        if missing_dimensions > 3:
            self._add_issue(
                "Performance", "warning",
                f"{missing_dimensions} Images Missing Width/Height",
                "Images without explicit dimensions cause layout shifts (CLS), hurting Core Web Vitals.",
                "MEDIUM",
                "Add width and height attributes to all <img> tags to prevent layout shifts.",
                "Easy"
            )

        scripts = self.soup.find_all("script")
        external_scripts = [s for s in scripts if s.get("src")]
        if len(external_scripts) > 10:
            self._add_issue(
                "Performance", "warning",
                f"Too Many External Scripts ({len(external_scripts)})",
                "Each external script is a separate HTTP request that blocks rendering.",
                "MEDIUM",
                "Combine scripts, use async/defer attributes, and remove unused third-party scripts.",
                "Medium"
            )

        stylesheets = self.soup.find_all("link", attrs={"rel": "stylesheet"})
        if len(stylesheets) > 5:
            self._add_issue(
                "Performance", "info",
                f"Multiple CSS Files ({len(stylesheets)})",
                "Multiple stylesheets increase HTTP requests and slow rendering.",
                "LOW",
                "Combine CSS files into one, or use critical CSS inline and defer the rest.",
                "Medium"
            )

        lazy_images = [img for img in images if img.get("loading") == "lazy"]
        if images and len(lazy_images) < len(images) * 0.5:
            self._add_issue(
                "Performance", "info",
                "Images Missing Lazy Loading",
                f"Only {len(lazy_images)}/{len(images)} images have lazy loading. Offscreen images load immediately.",
                "LOW",
                'Add loading="lazy" to images below the fold to improve initial load time.',
                "Easy"
            )

    def _audit_onpage_seo(self):
        title = self.soup.find("title")
        if not title or not title.text.strip():
            self._add_issue(
                "On-Page SEO", "critical",
                "Missing Title Tag",
                "No <title> tag found. Google uses this as the clickable headline in search results.",
                "HIGH",
                "Add a unique, descriptive <title> tag (50-60 characters) with your main keyword near the beginning.",
                "Easy"
            )
        else:
            title_text = title.text.strip()
            if len(title_text) > 60:
                self._add_issue(
                    "On-Page SEO", "warning",
                    f"Title Too Long ({len(title_text)} chars)",
                    "Title gets cut off in Google search results, hiding important keywords.",
                    "MEDIUM",
                    "Shorten title to 50-60 characters while keeping the main keyword at the start.",
                    "Easy"
                )
            elif len(title_text) < 30:
                self._add_issue(
                    "On-Page SEO", "info",
                    f"Title Too Short ({len(title_text)} chars)",
                    "Short titles miss opportunities to include secondary keywords.",
                    "LOW",
                    "Expand title to 50-60 characters with relevant keywords.",
                    "Easy"
                )

        meta_desc = self.soup.find("meta", attrs={"name": "description"})
        if not meta_desc or not meta_desc.get("content", "").strip():
            self._add_issue(
                "On-Page SEO", "critical",
                "Missing Meta Description",
                "No meta description. Google pulls random text, reducing click-through rates by up to 30%.",
                "HIGH",
                "Write a compelling meta description (150-160 chars) with a call-to-action and primary keyword.",
                "Easy"
            )
        else:
            desc_text = meta_desc.get("content", "").strip()
            if len(desc_text) > 160:
                self._add_issue(
                    "On-Page SEO", "warning",
                    f"Meta Description Too Long ({len(desc_text)} chars)",
                    "Description gets truncated in search results.",
                    "MEDIUM",
                    "Trim to 150-160 characters while keeping the value proposition and CTA.",
                    "Easy"
                )

        h1_tags = self.soup.find_all("h1")
        if not h1_tags:
            self._add_issue(
                "On-Page SEO", "critical",
                "Missing H1 Heading",
                "No H1 tag found. Google uses H1 to understand the main topic of the page.",
                "HIGH",
                "Add one unique H1 heading that includes your primary keyword and describes the page content.",
                "Easy"
            )
        elif len(h1_tags) > 1:
            self._add_issue(
                "On-Page SEO", "warning",
                f"Multiple H1 Tags ({len(h1_tags)})",
                "Multiple H1s confuse Google about the page's main topic.",
                "MEDIUM",
                "Use only one H1 per page. Convert extra H1s to H2s.",
                "Easy"
            )

        headings = self.soup.find_all(["h1", "h2", "h3", "h4", "h5", "h6"])
        prev_level = 0
        hierarchy_issues = []
        for h in headings:
            level = int(h.name[1])
            if level - prev_level > 1:
                hierarchy_issues.append(f"Jump from H{prev_level} to H{level}")
            prev_level = level

        if hierarchy_issues:
            self._add_issue(
                "On-Page SEO", "warning",
                "Broken Heading Hierarchy",
                f"Heading structure skips levels: {', '.join(hierarchy_issues[:3])}.",
                "MEDIUM",
                "Fix heading structure: H1 -> H2 -> H3. Never skip from H1 to H3.",
                "Easy"
            )

        images = self.soup.find_all("img")
        missing_alt = [img for img in images if not img.get("alt")]
        if missing_alt:
            self._add_issue(
                "On-Page SEO", "warning",
                f"{len(missing_alt)} Images Missing Alt Text",
                "Images without alt text are invisible to Google Images and screen readers.",
                "MEDIUM",
                "Add descriptive alt text to all images. Include keywords naturally where relevant.",
                "Easy"
            )

        canonical = self.soup.find("link", attrs={"rel": "canonical"})
        if not canonical:
            self._add_issue(
                "On-Page SEO", "warning",
                "Missing Canonical Tag",
                "Without canonical tags, duplicate content issues can split ranking signals.",
                "MEDIUM",
                f'Add <link rel="canonical" href="{self.url}"> to prevent duplicate content issues.',
                "Easy"
            )

        og_title = self.soup.find("meta", attrs={"property": "og:title"})
        if not og_title:
            self._add_issue(
                "On-Page SEO", "info",
                "Missing Open Graph Tags",
                "No Open Graph meta tags. Links shared on Facebook/Twitter/LinkedIn look unprofessional.",
                "LOW",
                "Add og:title, og:description, og:image, and og:url meta tags for better social sharing.",
                "Easy"
            )

        internal_links = []
        for a in self.soup.find_all("a", href=True):
            href = a["href"]
            if href.startswith("/") or self.domain in href:
                internal_links.append(href)

        if len(internal_links) < 3:
            self._add_issue(
                "On-Page SEO", "info",
                "Few Internal Links",
                f"Only {len(internal_links)} internal links found. Internal linking distributes page authority.",
                "LOW",
                "Add more contextual internal links to related pages using descriptive anchor text.",
                "Easy"
            )

    def _audit_technical(self):
        try:
            robots_url = urljoin(self.url, "/robots.txt")
            robots_resp = requests.get(robots_url, timeout=10)
            has_robots = robots_resp.status_code == 200
        except:
            has_robots = False

        if not has_robots:
            self._add_issue(
                "Technical SEO", "warning",
                "Missing robots.txt",
                "No robots.txt file found. Search engines may crawl pages you don't want indexed.",
                "MEDIUM",
                "Create a robots.txt file at /robots.txt to guide search engine crawlers.",
                "Easy"
            )

        try:
            sitemap_url = urljoin(self.url, "/sitemap.xml")
            sitemap_resp = requests.get(sitemap_url, timeout=10)
            has_sitemap = sitemap_resp.status_code == 200
        except:
            has_sitemap = False

        if not has_sitemap:
            self._add_issue(
                "Technical SEO", "warning",
                "Missing XML Sitemap",
                "No sitemap.xml found. Google may miss important pages during crawling.",
                "MEDIUM",
                "Create and submit an XML sitemap to Google Search Console.",
                "Easy"
            )

        schema = self.soup.find_all("script", attrs={"type": "application/ld+json"})
        if not schema:
            self._add_issue(
                "Technical SEO", "warning",
                "No Structured Data (Schema Markup)",
                "No JSON-LD schema found. Schema helps Google show rich snippets (stars, prices, events).",
                "MEDIUM",
                "Add Schema.org markup for your business type (LocalBusiness, Restaurant, etc.) using JSON-LD.",
                "Medium"
            )

        if len(self.url) > 100:
            self._add_issue(
                "Technical SEO", "info",
                "Long URL",
                f"URL is {len(self.url)} characters. Long URLs are harder to share and remember.",
                "LOW",
                "Keep URLs under 60 characters, use hyphens, and include the main keyword.",
                "Easy"
            )

        if self.response.history:
            redirects = len(self.response.history)
            if redirects > 2:
                self._add_issue(
                    "Technical SEO", "warning",
                    f"Long Redirect Chain ({redirects} hops)",
                    "Multiple redirects slow down page loading and waste crawl budget.",
                    "MEDIUM",
                    "Minimize redirects. Point old URLs directly to final destination.",
                    "Medium"
                )

        content_type = self.response.headers.get("Content-Type", "")
        if "charset" not in content_type.lower():
            self._add_issue(
                "Technical SEO", "info",
                "Missing Charset Declaration",
                "No charset in Content-Type header. May cause character rendering issues.",
                "LOW",
                'Add charset to Content-Type header: Content-Type: text/html; charset=utf-8',
                "Easy"
            )

    def _audit_security(self):
        if not self.url.startswith("https"):
            self._add_issue(
                "Security", "critical",
                "No HTTPS (Insecure Connection)",
                "Website uses HTTP. Google penalizes non-HTTPS sites. Browsers show 'Not Secure' warnings.",
                "HIGH",
                "Install an SSL certificate (free via Let's Encrypt) and redirect HTTP to HTTPS.",
                "Easy"
            )

        if self.url.startswith("https"):
            http_resources = []
            for tag in self.soup.find_all(["img", "script", "link", "iframe"]):
                src = tag.get("src") or tag.get("href")
                if src and src.startswith("http://"):
                    http_resources.append(src[:50])

            if http_resources:
                self._add_issue(
                    "Security", "warning",
                    f"Mixed Content ({len(http_resources)} HTTP resources on HTTPS page)",
                    "Loading HTTP resources on HTTPS pages breaks security and triggers browser warnings.",
                    "MEDIUM",
                    "Update all resource URLs to use https:// or relative protocol URLs (//domain.com).",
                    "Easy"
                )

        headers = self.response.headers
        security_headers = {
            "X-Content-Type-Options": "Prevents MIME-type sniffing attacks",
            "X-Frame-Options": "Prevents clickjacking attacks",
            "Content-Security-Policy": "Prevents XSS and data injection attacks",
            "Strict-Transport-Security": "Enforces HTTPS connections"
        }

        missing_headers = []
        for header, reason in security_headers.items():
            if header not in headers:
                missing_headers.append(f"{header} ({reason})")

        if missing_headers:
            self._add_issue(
                "Security", "info",
                f"Missing Security Headers ({len(missing_headers)})",
                f"Missing: {', '.join(missing_headers[:2])}...",
                "LOW",
                "Add security headers in your server config (.htaccess, nginx.conf, or Cloudflare).",
                "Medium"
            )

    def _audit_mobile(self):
        viewport = self.soup.find("meta", attrs={"name": "viewport"})
        if not viewport:
            self._add_issue(
                "Mobile", "critical",
                "Missing Viewport Meta Tag",
                "No viewport tag. Website will not display correctly on mobile devices.",
                "HIGH",
                'Add: <meta name="viewport" content="width=device-width, initial-scale=1.0">',
                "Easy"
            )

        html_str = str(self.soup)
        if "width=" in html_str:
            fixed_widths = re.findall(r'width[:=]\s*["']?(\d+)px', html_str)
            if fixed_widths:
                self._add_issue(
                    "Mobile", "warning",
                    "Fixed Pixel Widths Detected",
                    f"Found {len(fixed_widths)} elements with fixed pixel widths that may break on mobile.",
                    "MEDIUM",
                    "Use responsive units (%, vw, rem) instead of px for widths.",
                    "Medium"
                )

        small_links = []
        for a in self.soup.find_all("a"):
            text = a.get_text(strip=True)
            if len(text) < 3:
                small_links.append(text)

        if len(small_links) > 5:
            self._add_issue(
                "Mobile", "info",
                "Small Touch Targets",
                f"{len(small_links)} links have very short text, making them hard to tap on mobile.",
                "LOW",
                "Ensure all clickable elements are at least 48x48 pixels for easy mobile tapping.",
                "Easy"
            )

    def _audit_content(self):
        text = self.soup.get_text(separator=" ", strip=True)
        words = text.split()
        word_count = len(words)

        if word_count < 300:
            self._add_issue(
                "Content", "warning",
                f"Thin Content ({word_count} words)",
                "Page has very little text. Google prefers comprehensive content (1000+ words for main pages).",
                "MEDIUM",
                "Expand content with valuable information, FAQs, case studies, and detailed explanations.",
                "Medium"
            )
        elif word_count < 600:
            self._add_issue(
                "Content", "info",
                f"Short Content ({word_count} words)",
                "Content could be more comprehensive to compete for competitive keywords.",
                "LOW",
                "Aim for 1000+ words on main pages with detailed, original content.",
                "Medium"
            )

        paragraphs = self.soup.find_all("p")
        para_texts = [p.get_text(strip=True) for p in paragraphs if len(p.get_text(strip=True)) > 50]
        if len(para_texts) != len(set(para_texts)):
            self._add_issue(
                "Content", "info",
                "Potential Duplicate Paragraphs",
                "Some paragraphs appear multiple times on the page.",
                "LOW",
                "Remove duplicate content and ensure each paragraph is unique and valuable.",
                "Easy"
            )

    def _audit_accessibility(self):
        forms = self.soup.find_all(["input", "textarea", "select"])
        missing_labels = 0
        for form in forms:
            if not form.get("id") or not self.soup.find("label", attrs={"for": form.get("id")}):
                if not form.get("aria-label") and not form.get("placeholder"):
                    missing_labels += 1

        if missing_labels > 0:
            self._add_issue(
                "Accessibility", "warning",
                f"{missing_labels} Form Fields Missing Labels",
                "Form fields without labels are inaccessible to screen readers.",
                "MEDIUM",
                "Add <label> tags with 'for' attribute matching input 'id', or use aria-label.",
                "Easy"
            )

        inline_styles = self.soup.find_all(style=True)
        light_on_light = 0
        for tag in inline_styles:
            style = tag.get("style", "").lower()
            if "color:#fff" in style or "color: white" in style:
                if "background:#fff" in style or "background: white" in style:
                    light_on_light += 1

        if light_on_light > 0:
            self._add_issue(
                "Accessibility", "warning",
                "Potential Low Color Contrast",
                "Some elements may have insufficient color contrast for visually impaired users.",
                "MEDIUM",
                "Ensure text contrast ratio is at least 4.5:1. Use tools like WebAIM Contrast Checker.",
                "Easy"
            )

        html_tag = self.soup.find("html")
        if not html_tag or not html_tag.get("lang"):
            self._add_issue(
                "Accessibility", "info",
                "Missing Language Attribute",
                "No lang attribute on <html> tag. Screen readers may mispronounce content.",
                "LOW",
                'Add lang attribute: <html lang="en"> (or your language code).',
                "Easy"
            )

    def _audit_social(self):
        twitter_card = self.soup.find("meta", attrs={"name": "twitter:card"})
        if not twitter_card:
            self._add_issue(
                "Social Media", "info",
                "Missing Twitter Card Tags",
                "No Twitter Card meta tags. Links shared on Twitter show without preview images.",
                "LOW",
                "Add twitter:card, twitter:title, twitter:description, and twitter:image meta tags.",
                "Easy"
            )

    def _calculate_scores(self):
        categories = {}
        for issue in self.all_issues:
            cat = issue["category"]
            if cat not in categories:
                categories[cat] = {"critical": 0, "warning": 0, "info": 0, "total": 0}
            categories[cat][issue["severity"]] += 1
            categories[cat]["total"] += 1

        self.scores = {}
        for cat, counts in categories.items():
            score = max(0, 100 - (counts["critical"] * 15) - (counts["warning"] * 5) - (counts["info"] * 1))
            self.scores[cat] = {
                "score": score,
                "critical": counts["critical"],
                "warning": counts["warning"],
                "info": counts["info"],
                "total": counts["total"]
            }

        if self.scores:
            self.overall_score = round(sum(s["score"] for s in self.scores.values()) / len(self.scores))
        else:
            self.overall_score = 100

    def _generate_fixes(self):
        severity_order = {"critical": 0, "warning": 1, "info": 2}
        impact_order = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}

        self.all_issues.sort(key=lambda x: (
            severity_order.get(x["severity"], 3),
            impact_order.get(x["impact"], 3)
        ))

        for i, issue in enumerate(self.all_issues, 1):
            issue["priority"] = i

    def _build_report(self):
        return {
            "url": self.url,
            "domain": self.domain,
            "analyzed_at": datetime.now().strftime("%B %d, %Y at %I:%M %p"),
            "overall_score": self.overall_score,
            "load_time": self.load_time,
            "total_issues": len(self.all_issues),
            "critical_count": sum(1 for i in self.all_issues if i["severity"] == "critical"),
            "warning_count": sum(1 for i in self.all_issues if i["severity"] == "warning"),
            "info_count": sum(1 for i in self.all_issues if i["severity"] == "info"),
            "scores": self.scores,
            "issues": self.all_issues,
            "quick_wins": [i for i in self.all_issues if i["difficulty"] == "Easy" and i["severity"] in ["critical", "warning"]][:5]
        }


HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Instant SEO Auditor - Complete Website Analysis</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Oxygen, Ubuntu, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            color: #333;
        }
        .container { max-width: 1200px; margin: 0 auto; padding: 40px 20px; }
        .header { text-align: center; color: white; margin-bottom: 40px; }
        .header h1 { font-size: 42px; margin-bottom: 10px; text-shadow: 0 2px 10px rgba(0,0,0,0.2); }
        .header p { font-size: 18px; opacity: 0.9; }
        .search-box {
            background: white;
            border-radius: 16px;
            padding: 30px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.15);
            margin-bottom: 30px;
            display: flex;
            gap: 15px;
            align-items: center;
        }
        .search-box input {
            flex: 1;
            padding: 16px 24px;
            border: 2px solid #e2e8f0;
            border-radius: 12px;
            font-size: 16px;
            outline: none;
            transition: border-color 0.2s;
        }
        .search-box input:focus { border-color: #667eea; }
        .search-box button {
            padding: 16px 40px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 12px;
            font-size: 16px;
            font-weight: 600;
            cursor: pointer;
            transition: transform 0.2s, box-shadow 0.2s;
        }
        .search-box button:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 30px rgba(102, 126, 234, 0.4);
        }
        .loading { display: none; text-align: center; color: white; padding: 40px; }
        .loading.active { display: block; }
        .spinner {
            width: 50px; height: 50px;
            border: 4px solid rgba(255,255,255,0.3);
            border-top-color: white;
            border-radius: 50%;
            animation: spin 1s linear infinite;
            margin: 0 auto 20px;
        }
        @keyframes spin { to { transform: rotate(360deg); } }
        .results { display: none; }
        .results.active { display: block; }
        .score-section {
            background: white;
            border-radius: 16px;
            padding: 40px;
            margin-bottom: 30px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.1);
            text-align: center;
        }
        .score-circle {
            width: 180px; height: 180px;
            border-radius: 50%;
            margin: 0 auto 20px;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            color: white;
            font-weight: bold;
        }
        .score-circle.critical { background: linear-gradient(135deg, #ff6b6b, #ee5a5a); }
        .score-circle.warning { background: linear-gradient(135deg, #feca57, #ff9f43); }
        .score-circle.good { background: linear-gradient(135deg, #1dd1a1, #10ac84); }
        .score-number { font-size: 56px; line-height: 1; }
        .score-label { font-size: 14px; opacity: 0.9; margin-top: 5px; }
        .score-text { font-size: 24px; font-weight: 700; margin-top: 10px; }
        .score-text.critical { color: #ee5a5a; }
        .score-text.warning { color: #ff9f43; }
        .score-text.good { color: #10ac84; }
        .stats-bar { display: flex; justify-content: center; gap: 30px; margin-top: 20px; }
        .stat-item { text-align: center; }
        .stat-value { font-size: 28px; font-weight: bold; }
        .stat-value.critical { color: #ee5a5a; }
        .stat-value.warning { color: #ff9f43; }
        .stat-value.info { color: #3b82f6; }
        .stat-label { font-size: 12px; color: #999; }
        .category-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px; margin-top: 30px; }
        .category-card { background: #f8f9fa; border-radius: 12px; padding: 20px; text-align: center; border-left: 4px solid; }
        .category-card.critical { border-left-color: #ee5a5a; }
        .category-card.warning { border-left-color: #ff9f43; }
        .category-card.good { border-left-color: #10ac84; }
        .category-name { font-size: 14px; color: #666; margin-bottom: 8px; }
        .category-score { font-size: 32px; font-weight: bold; }
        .category-score.critical { color: #ee5a5a; }
        .category-score.warning { color: #ff9f43; }
        .category-score.good { color: #10ac84; }
        .category-issues { font-size: 12px; color: #999; margin-top: 5px; }
        .quick-wins { background: white; border-radius: 16px; padding: 30px; margin-bottom: 30px; box-shadow: 0 10px 40px rgba(0,0,0,0.1); }
        .section-title { font-size: 24px; font-weight: 700; margin-bottom: 20px; display: flex; align-items: center; gap: 10px; }
        .quick-win-item { background: linear-gradient(135deg, #e8f5e9, #c8e6c9); border-radius: 12px; padding: 20px; margin-bottom: 15px; border-left: 4px solid #4caf50; }
        .quick-win-title { font-weight: 700; color: #2e7d32; margin-bottom: 8px; }
        .quick-win-fix { color: #555; font-size: 14px; line-height: 1.6; }
        .quick-win-tag { display: inline-block; background: #4caf50; color: white; padding: 3px 12px; border-radius: 20px; font-size: 12px; margin-top: 10px; }
        .issues-section { background: white; border-radius: 16px; padding: 30px; margin-bottom: 30px; box-shadow: 0 10px 40px rgba(0,0,0,0.1); }
        .issue-item { border-radius: 12px; padding: 20px; margin-bottom: 15px; border-left: 4px solid; }
        .issue-item.critical { background: #fff5f5; border-left-color: #ee5a5a; }
        .issue-item.warning { background: #fffbeb; border-left-color: #ff9f43; }
        .issue-item.info { background: #f0f9ff; border-left-color: #3b82f6; }
        .issue-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; flex-wrap: wrap; gap: 10px; }
        .issue-title { font-weight: 700; font-size: 16px; }
        .issue-badges { display: flex; gap: 8px; flex-wrap: wrap; }
        .badge { padding: 4px 12px; border-radius: 20px; font-size: 11px; font-weight: 600; text-transform: uppercase; }
        .badge.critical { background: #fee; color: #c33; }
        .badge.warning { background: #ffeaa7; color: #b7791f; }
        .badge.info { background: #e0f2fe; color: #0369a1; }
        .badge.impact-high { background: #fee; color: #c33; }
        .badge.impact-medium { background: #ffeaa7; color: #b7791f; }
        .badge.impact-low { background: #e0f2fe; color: #0369a1; }
        .badge.difficulty-easy { background: #dcfce7; color: #166534; }
        .badge.difficulty-medium { background: #fef3c7; color: #92400e; }
        .badge.difficulty-hard { background: #fee2e2; color: #991b1b; }
        .issue-description { color: #555; margin-bottom: 12px; line-height: 1.6; }
        .issue-fix { background: white; border-radius: 8px; padding: 15px; border: 1px solid #e2e8f0; }
        .issue-fix-label { font-size: 12px; font-weight: 700; color: #667eea; text-transform: uppercase; margin-bottom: 8px; }
        .issue-fix-text { color: #444; font-size: 14px; line-height: 1.6; }
        .filter-tabs { display: flex; gap: 10px; margin-bottom: 20px; flex-wrap: wrap; }
        .filter-tab { padding: 8px 20px; border-radius: 25px; border: 2px solid #e2e8f0; background: white; cursor: pointer; font-size: 14px; font-weight: 500; transition: all 0.2s; }
        .filter-tab:hover, .filter-tab.active { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; border-color: transparent; }
        .footer { text-align: center; color: rgba(255,255,255,0.7); padding: 30px; font-size: 14px; }
        @media (max-width: 768px) {
            .header h1 { font-size: 28px; }
            .search-box { flex-direction: column; }
            .search-box input, .search-box button { width: 100%; }
            .category-grid { grid-template-columns: repeat(2, 1fr); }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>&#128269; Instant SEO Auditor</h1>
            <p>Complete website analysis with actionable fix recommendations</p>
        </div>
        <div class="search-box">
            <input type="text" id="urlInput" placeholder="Enter website URL (e.g., example.com)" value="{{ url if url else '' }}">
            <button onclick="analyzeWebsite()">Analyze Website</button>
        </div>
        <div class="loading" id="loading">
            <div class="spinner"></div>
            <h3>Analyzing website...</h3>
            <p>This may take 10-30 seconds</p>
        </div>
        {% if report %}
        <div class="results active" id="results">
            <div class="score-section">
                <div class="score-circle {{ 'critical' if report.overall_score < 50 else 'warning' if report.overall_score < 80 else 'good' }}">
                    <div class="score-number">{{ report.overall_score }}</div>
                    <div class="score-label">/ 100</div>
                </div>
                <div class="score-text {{ 'critical' if report.overall_score < 50 else 'warning' if report.overall_score < 80 else 'good' }}">
                    {% if report.overall_score >= 80 %}Excellent!{% elif report.overall_score >= 50 %}Needs Improvement{% else %}Critical Issues Found{% endif %}
                </div>
                <p style="color: #666; margin-top: 10px;">
                    {{ report.domain }} &bull; Analyzed on {{ report.analyzed_at }}
                </p>
                <div class="stats-bar">
                    <div class="stat-item">
                        <div class="stat-value critical">{{ report.critical_count }}</div>
                        <div class="stat-label">Critical</div>
                    </div>
                    <div class="stat-item">
                        <div class="stat-value warning">{{ report.warning_count }}</div>
                        <div class="stat-label">Warnings</div>
                    </div>
                    <div class="stat-item">
                        <div class="stat-value info">{{ report.info_count }}</div>
                        <div class="stat-label">Suggestions</div>
                    </div>
                </div>
                <div class="category-grid">
                    {% for cat, data in report.scores.items() %}
                    <div class="category-card {{ 'critical' if data.score < 50 else 'warning' if data.score < 80 else 'good' }}">
                        <div class="category-name">{{ cat }}</div>
                        <div class="category-score {{ 'critical' if data.score < 50 else 'warning' if data.score < 80 else 'good' }}">{{ data.score }}</div>
                        <div class="category-issues">{{ data.critical }} critical &bull; {{ data.warning }} warnings</div>
                    </div>
                    {% endfor %}
                </div>
            </div>
            {% if report.quick_wins %}
            <div class="quick-wins">
                <h2 class="section-title">&#9889; Quick Wins (Fix These First)</h2>
                <p style="color: #666; margin-bottom: 20px;">These issues are easy to fix and have high impact on your SEO.</p>
                {% for win in report.quick_wins %}
                <div class="quick-win-item">
                    <div class="quick-win-title">#{{ win.priority }} {{ win.title }}</div>
                    <div class="quick-win-fix">{{ win.fix }}</div>
                    <span class="quick-win-tag">{{ win.impact }} IMPACT &bull; {{ win.difficulty }}</span>
                </div>
                {% endfor %}
            </div>
            {% endif %}
            <div class="issues-section">
                <h2 class="section-title">&#128203; All Issues & Fixes</h2>
                <div class="filter-tabs">
                    <div class="filter-tab active" onclick="filterIssues('all')">All ({{ report.total_issues }})</div>
                    <div class="filter-tab" onclick="filterIssues('critical')">Critical ({{ report.critical_count }})</div>
                    <div class="filter-tab" onclick="filterIssues('warning')">Warnings ({{ report.warning_count }})</div>
                    <div class="filter-tab" onclick="filterIssues('info')">Suggestions ({{ report.info_count }})</div>
                </div>
                {% for issue in report.issues %}
                <div class="issue-item {{ issue.severity }}" data-severity="{{ issue.severity }}">
                    <div class="issue-header">
                        <span class="issue-title">#{{ issue.priority }} {{ issue.title }}</span>
                        <div class="issue-badges">
                            <span class="badge {{ issue.severity }}">{{ issue.severity }}</span>
                            <span class="badge impact-{{ issue.impact.lower() }}">{{ issue.impact }}</span>
                            <span class="badge difficulty-{{ issue.difficulty.lower() }}">{{ issue.difficulty }}</span>
                        </div>
                    </div>
                    <div class="issue-description">{{ issue.description }}</div>
                    <div class="issue-fix">
                        <div class="issue-fix-label">&#128295; How to Fix</div>
                        <div class="issue-fix-text">{{ issue.fix }}</div>
                    </div>
                </div>
                {% endfor %}
            </div>
        </div>
        {% endif %}
        <div class="footer">
            <p>Instant SEO Auditor &bull; Built with Python & Flask &bull; 2026</p>
        </div>
    </div>
    <script>
        function analyzeWebsite() {
            const url = document.getElementById('urlInput').value.trim();
            if (!url) { alert('Please enter a website URL'); return; }
            document.getElementById('loading').classList.add('active');
            document.getElementById('results').style.display = 'none';
            window.location.href = '/audit?url=' + encodeURIComponent(url);
        }
        document.getElementById('urlInput').addEventListener('keypress', function(e) {
            if (e.key === 'Enter') analyzeWebsite();
        });
        function filterIssues(severity) {
            const items = document.querySelectorAll('.issue-item');
            const tabs = document.querySelectorAll('.filter-tab');
            tabs.forEach(t => t.classList.remove('active'));
            event.target.classList.add('active');
            items.forEach(item => {
                if (severity === 'all' || item.dataset.severity === severity) {
                    item.style.display = 'block';
                } else {
                    item.style.display = 'none';
                }
            });
        }
    </script>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE, url=None, report=None)

@app.route("/audit")
def audit():
    url = request.args.get("url", "")
    if not url:
        return render_template_string(HTML_TEMPLATE, url=None, report=None)

    auditor = CompleteSEOAuditor(url)
    report = auditor.run_full_audit()

    if "error" in report:
        return f"<h1>Error</h1><p>{report['error']}</p><a href='/'>Go back</a>"

    return render_template_string(HTML_TEMPLATE, url=url, report=report)

@app.route("/api/audit")
def api_audit():
    url = request.args.get("url", "")
    if not url:
        return jsonify({"error": "No URL provided"}), 400

    auditor = CompleteSEOAuditor(url)
    report = auditor.run_full_audit()
    return jsonify(report)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)

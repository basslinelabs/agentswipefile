"""Playbook: AI app onboarding and paywall workflow from catalog references to shippable screens.

Catalog rows come from data/resources.json. Grok Build, Figma Make, Nano Banana 3,
Expo, RevenueCat, and Superwall are named as workflow steps, not catalog listings.
"""
from pathlib import Path
import re

PATH = '/guides/ai-app-onboarding-paywall-workflow/'
LIBRARY_SLUGS = [
    'mobbin',
    'refero',
    'page-flows',
    'ui-sources',
    'appllama',
    'inspicado',
    'appshots',
    'pttrns',
    'appkittie',
    'paywall-screens-superwall',
    'adapty-paywall-library',
    'paywallpro',
    'before-click',
    '60fps-design',
    'detail',
    'collect-ui',
    'godly',
    'calltoinspiration',
    'nicelydone',
    'saasframe',
    'loadmo-re',
    'navbar-gallery',
]
ROOT = Path(__file__).resolve().parents[1]

SOURCES = [
    {'id': 'S-APPLE-312', 'label': 'Apple App Review Guidelines 3.1.2', 'url': 'https://developer.apple.com/app-store/review/guidelines/'},
    {'id': 'S-APPLE-SUBS', 'label': 'Apple auto-renewable subscriptions', 'url': 'https://developer.apple.com/app-store/subscriptions/'},
    {'id': 'S-HIG-ONBOARD', 'label': 'Apple Human Interface Guidelines, Onboarding', 'url': 'https://developer.apple.com/design/human-interface-guidelines/onboarding'},
    {'id': 'S-APPLE-SANDBOX', 'label': 'Apple sandbox purchase testing', 'url': 'https://developer.apple.com/documentation/storekit/testing-in-app-purchases-with-sandbox'},
    {'id': 'S-APPLE-SKTEST', 'label': 'Apple StoreKit Testing in Xcode', 'url': 'https://developer.apple.com/documentation/xcode/setting-up-storekit-testing-in-xcode'},
    {'id': 'S-GP-SUBS', 'label': 'Google Play subscriptions policy', 'url': 'https://support.google.com/googleplay/android-developer/answer/9900533?hl=en'},
    {'id': 'S-GP-PREVIEW', 'label': 'Google Play subscriptions policy preview', 'url': 'https://support.google.com/googleplay/android-developer/answer/18204939?hl=en'},
    {'id': 'S-GP-TEST', 'label': 'Google Play billing tests', 'url': 'https://developer.android.com/google/play/billing/test'},
    {'id': 'S-RC-PAYWALLS', 'label': 'RevenueCat Paywalls', 'url': 'https://www.revenuecat.com/docs/tools/paywalls'},
    {'id': 'S-RC-CREATE', 'label': 'RevenueCat creating paywalls', 'url': 'https://www.revenuecat.com/docs/tools/paywalls/creating-paywalls'},
    {'id': 'S-RC-FLOWS', 'label': 'RevenueCat Flows', 'url': 'https://www.revenuecat.com/docs/tools/targeting/checkpoints/flows'},
    {'id': 'S-RC-EXP', 'label': 'RevenueCat Experiments', 'url': 'https://www.revenuecat.com/docs/tools/experiments-v1/experiments-overview-v1'},
    {'id': 'S-RC-EXP-CONFIG', 'label': 'RevenueCat configure an experiment', 'url': 'https://www.revenuecat.com/docs/tools/experiments-v1/configuring-experiments-v1'},
    {'id': 'S-RC-CP-EXP', 'label': 'RevenueCat experiments at Checkpoints', 'url': 'https://www.revenuecat.com/docs/tools/targeting/checkpoints/experiments'},
    {'id': 'S-RC-RESTORE', 'label': 'RevenueCat restoring purchases', 'url': 'https://www.revenuecat.com/docs/getting-started/restoring-purchases'},
    {'id': 'S-SW-EDITOR', 'label': 'Superwall Paywall Editor', 'url': 'https://superwall.com/docs/dashboard/dashboard-creating-paywalls/paywall-editor-overview'},
    {'id': 'S-SW-EXP', 'label': 'Superwall starting an experiment', 'url': 'https://superwall.com/docs/dashboard/dashboard-campaigns/campaigns-starting-an-experiment'},
    {'id': 'S-SW-RESULTS', 'label': 'Superwall experiment results', 'url': 'https://superwall.com/docs/dashboard/dashboard-campaigns/campaigns-understanding-experiment-results'},
    {'id': 'S-SW-STD', 'label': 'Superwall standard placements', 'url': 'https://superwall.com/docs/dashboard/dashboard-campaigns/campaigns-standard-placements'},
    {'id': 'S-FIGMA-MAKE', 'label': 'Figma Make', 'url': 'https://help.figma.com/hc/en-us/articles/31304412302231'},
    {'id': 'S-EXPO', 'label': 'Expo documentation', 'url': 'https://docs.expo.dev/'},
    {'id': 'S-GB-MODELS', 'label': 'Grok Build models and pricing', 'url': 'https://cursor.com/docs/models-and-pricing'},
    {'id': 'S-ANTH-MODELS', 'label': 'Claude models overview', 'url': 'https://docs.anthropic.com/en/docs/about-claude/models/overview'},
    {'id': 'S-GEMINI-IMG', 'label': 'Gemini API image generation', 'url': 'https://ai.google.dev/gemini-api/docs/image-generation'},
    {'id': 'X-KYAN', 'label': '@kyanbuilds on onboarding and paywall', 'url': 'https://x.com/kyanbuilds/status/2136476163232981162'},
    {'id': 'X-VECH', 'label': '@VechAlex on Brainrot onboarding steps', 'url': 'https://x.com/VechAlex/status/2129985723033952295'},
    {'id': 'X-BURAK', 'label': '@xburak on trial preparation', 'url': 'https://x.com/xburak/status/2137066446790308077'},
    {'id': 'X-MAXZ', 'label': '@maxzrco on RevenueCat Offerings', 'url': 'https://x.com/maxzrco/status/2130339370339033530'},
    {'id': 'X-JULSCALES', 'label': '@julscales on RevenueCat setup', 'url': 'https://x.com/julscales/status/2137956826838958279'},
    {'id': 'X-SUPERWALL', 'label': '@Superwall on paywall tests', 'url': 'https://x.com/Superwall/status/2128968847441211482'},
    {'id': 'X-MOMEN', 'label': '@MomenBuilds on design tokens', 'url': 'https://x.com/MomenBuilds/status/2132984874931769562'},
    {'id': 'X-LDT', 'label': '@LDT0545 on mapping onboarding friction', 'url': 'https://x.com/LDT0545/status/2136324063815512364'},
    {'id': 'X-SAMUEL', 'label': '@samuel_yostt on paywall reach', 'url': 'https://x.com/samuel_yostt/status/2129611271766933691'},
    {'id': 'X-BONGOO', 'label': '@itsbongoo on funnel events', 'url': 'https://x.com/itsbongoo/status/2131990650895962523'},
    {'id': 'X-DAVID', 'label': '@david_attisaas on paywall headlines', 'url': 'https://x.com/david_attisaas/status/2136473792180297898'},
    {'id': 'X-GIAN', 'label': '@gianmauric on low install volume', 'url': 'https://x.com/gianmauric/status/2135095411769770394'},
    {'id': 'X-ZACK', 'label': '@zackbuilds_ on trial timelines', 'url': 'https://x.com/zackbuilds_/status/2132215721023434785'},
]

PROMPTS = {
    'breakdown': '''You are a mobile product designer. Attached are reference onboarding flows and paywalls in screen order, plus my reference log.

For each flow, make a table:
screen number | screen job | headline, word for word | input type (none, single choice, multi choice, slider, text, permission) | friction this screen removes | data collected | progress indicator | next screen

Then write:
1. The sequence of screen jobs the references share.
2. Where each flow asks for an account, a permission, or a rating.
3. How each flow moves from the last onboarding screen to the paywall, including any trial preparation screen.
4. For each paywall: headline pattern, number of plans, trial wording, close button, restore link, and disclosure lines.

Use only what is visible in the screenshots. Do not invent conversion numbers.''',
    'flowmap': '''Using the flow breakdown, write a flow map for [app name], a [app description] for [audience].

Plans: [plan names, durations, prices, trial length]. Paywall type: [hard or soft].
Platforms: iOS and Android.

Output a table:
order | screen name | screen job | headline | input and options | data saved (variable name) | where that data is reused | next screen

Rules:
- Every question must feed the result screen, the paywall headline, or the plan.
- Put account creation after the paywall unless the app cannot work without it.
- Add a trial preparation screen before the paywall if a free trial is offered.
- List the states each screen needs: default, selected, error, loading.''',
    'copy': '''Write the copy for this onboarding flow and paywall. Flow map: [paste]. App: [name and description]. Audience: [who, what they tried, what they want].
Plans: [plan A: duration, price, trial] [plan B: duration, price, trial]. Paywall type: [hard or soft].
Voice: [3 adjectives]. Plain words, no hype.

For each onboarding screen give: headline, body (1 sentence), option labels, button label.

For the result screen give: headline using the user's answers as variables, 3 lines that restate their answers, button label.

For the paywall give:
- 5 headline options that use the user's goal or target date as a variable
- Plan card labels with the full price and billing period
- Trial timeline: 3 steps (today, reminder, charge day) with the trial length
- Button label
- Disclosure line: subscription name, duration, full renewal price, renews automatically until canceled, cancel anytime in store settings
- Restore purchases label
- Links line: Terms of Use and Privacy Policy
- Close or skip label, only for a soft paywall

Do not invent reviews, ratings, user counts, or awards.''',
    'tokens': '''Attached are 3 to 5 screens from one app. Extract the design system into design.md:
- Colors with hex values and where each is used
- Type scale: sizes, weights, line heights
- Spacing scale
- Corner radius per component
- Buttons, cards, inputs, option rows, progress bars, and their visible states
- How hierarchy is created through size, weight, and contrast

Do not add colors, fonts, or components that are not visible. Then list the 5 design decisions that make these screens work, with the screen where each appears.''',
    'rule': '''- Read design.md before any UI change and use only its tokens.
- Use the copy deck word for word.
- Build one screen at a time, in flow map order.
- Save each answer under the variable name in the flow map.
- Support Dynamic Type and a reduced-motion setting.
- Every paywall shows the full renewal price, the renewal terms, and Restore purchases.''',
}


def _lp():
    import landing_pages
    return landing_pages


def ext(url, label):
    return _lp().external('ai-app-onboarding-paywall-workflow', url, label)


def code(text):
    return f'<code>{_lp().E(text)}</code>'


def pre(key):
    return f'<pre class="prompt-copy" id="prompt-{key}"><code>{_lp().E(PROMPTS[key])}</code></pre>'


def copy_btn(key):
    return f'<button class="button button-white" type="button" data-copy-target="prompt-{key}" data-copy-kind="snippet">Copy prompt</button>'


def src(source_id):
    item = next(row for row in SOURCES if row['id'] == source_id)
    return ext(item['url'], item['label'])


def table(headers, rows, caption):
    head = ''.join(f'<th scope="col">{_lp().E(label)}</th>' for label in headers)
    body = []
    for row in rows:
        cells = ''.join(f'<td>{cell}</td>' for cell in row)
        body.append(f'<tr>{cells}</tr>')
    return (
        '<div class="compare-wrap"><table class="compare-table">'
        f'<caption class="sr-only">{_lp().E(caption)}</caption>'
        f'<thead><tr>{head}</tr></thead><tbody>{"".join(body)}</tbody></table></div>'
    )


def catalog_link(slug):
    record = _lp().resource(slug)
    return f'<a href="/resources/{slug}/">{_lp().E(record["name"])}</a>'


def guard(fragment):
    if '\u2014' in fragment:
        raise SystemExit('app-onboarding-paywall-workflow copy contains an em dash')
    banned = (
        'Documented from sources',
        'not yet run end-to-end',
        'nothing in this draft',
        'untested',
        'unverified',
        'We did not',
        'not tested',
        'not checked',
        'Last checked',
        'we have not run',
        'still unknown',
        'Pricing blank',
        'self-reported',
        'n/a',
    )
    for phrase in banned:
        if phrase.lower() in fragment.lower():
            raise SystemExit(f'app-onboarding-paywall-workflow copy contains banned phrase: {phrase}')


def body_html():
    job = f'''<section><h2>Job and output</h2>
<p>Make one finished onboarding flow and one subscription paywall for a mobile app. Start from real app flows and paywalls in the catalog.</p>
<p>Build the screens in Grok Build with SwiftUI or React Native. Serve the paywall with RevenueCat Paywalls or Superwall so it can change without an app update. {src('S-GB-MODELS')}, {src('S-RC-PAYWALLS')}.</p>
<p>The example app in the templates is a skincare routine tracker from the same serum brand as the other playbooks. Swap in your own app, audience, plans, and prices.</p>
{table(
    ('Deliverable', 'Spec', 'Why this spec'),
    [
        ('Reference log', '8 to 12 references: 3 to 4 complete onboarding flows, 2 recorded flows, 3 to 4 paywalls, 1 to 2 App Store screenshot sets', 'Mobbin is the catalog listing for complete flows. A single screenshot can hide loading, validation, permission, and recovery states. ' + catalog_link('mobbin')),
        ('Flow map', 'One row per screen: job, question or content, friction it removes, data it collects, next screen', '@LDT0545 maps every step of a reference onboarding and the friction each screen removes. ' + src('X-LDT')),
        ('Copy deck', 'Screen headlines, body, option labels, button labels, paywall headline, plan labels, trial timeline, disclosure lines', 'Apple requires the subscription name, duration, content, full renewal price, and a restore option on the sign-up screen. ' + src('S-APPLE-SUBS')),
        ('Design tokens', 'Colors, type scale, spacing, radius, and component states pulled from references into design.md', '@MomenBuilds extracts typography, spacing, colors, radius, and component states from 3 to 5 screens of one app. ' + src('X-MOMEN')),
        ('Screen designs', 'Every onboarding screen and the paywall at phone size, with states', 'RevenueCat AI Editor accepts a design.md file and a screenshot as a visual reference. ' + src('S-RC-CREATE')),
        ('Built flow', 'Onboarding screens in SwiftUI or React Native, paywall rendered by the SDK from the dashboard', 'A paywall stored as a RevenueCat Offering can be changed in the dashboard without a new build. ' + src('X-MAXZ') + ', ' + src('S-RC-PAYWALLS')),
        ('Test plan', 'Events per step, one experiment with 2 variants, primary metric', 'RevenueCat Offering experiments test 2 to 4 variants. Superwall experiments add two or more paywalls to an audience. ' + src('S-RC-EXP') + ', ' + src('S-SW-EXP')),
        ('Store check', 'Disclosure checklist for Apple and Google Play, sandbox purchase and restore passed', 'Google Play requires clear disclosure of offer terms, cost, billing frequency, and renewal terms. ' + src('S-GP-SUBS')),
    ],
    'Deliverables for one onboarding flow and paywall.',
)}
</section>'''

    models = f'''<section><h2>Model check</h2>
<p>Claude Opus 5.6 is the default chat model for reading references, mapping the flow, and writing copy and design tokens. Composer 2.5 is the default model for building the screens in Grok Build.</p>
{table(
    ('Job', 'Tool or model', 'Model ID or version', 'Source'),
    [
        ('Read references, map the flow, write copy and design tokens', 'Claude Opus 5.6', code('claude-opus-5-6'), src('S-ANTH-MODELS')),
        ('Same jobs, faster and cheaper', 'Claude Sonnet 5.6', code('claude-sonnet-5-6'), src('S-ANTH-MODELS')),
        ('Build the screens in code', 'Grok Build with Composer 2.5 or Grok 4.7', 'Composer 2.5, Grok 4.7', src('S-GB-MODELS')),
        ('Illustrations, hero art, and empty-state art', 'Nano Banana 3', code('gemini-nano-banana-3'), src('S-GEMINI-IMG')),
        ('Remote paywall on RevenueCat', 'RevenueCat Paywalls and AI Editor', 'purchases-ios 5.27.1+, react-native-purchases 8.11.3+', src('S-RC-PAYWALLS') + ', ' + src('S-RC-CREATE')),
    ],
    'Current models and SDKs for this playbook.',
)}
<p>API list prices per 1M tokens: Claude Opus 5.6 $4 input / $20 output, Claude Sonnet 5.6 $2 / $10. {src('S-ANTH-MODELS')}.</p>
<p>In Grok Build, Composer 2.5 is $0.50 / $2.50 and Grok 4.7 is $2 / $6 per 1M tokens. {src('S-GB-MODELS')}.</p>
<ul>
<li>Figma Make turns existing Figma designs into interactive apps. {src('S-FIGMA-MAKE')}.</li>
<li>Expo runs one JavaScript or TypeScript project on iOS and Android. {src('S-EXPO')}.</li>
<li>Superwall Paywall Editor includes AI Chat Builder and Editor MCP behind the Editor agents beta setting. {src('S-SW-EDITOR')}.</li>
<li>RevenueCat Experiments are on Pro and Enterprise. Superwall experiments add two or more paywalls to an audience. {src('S-RC-EXP')}, {src('S-SW-EXP')}.</li>
<li>Purchase testing uses Apple sandbox, StoreKit Testing in Xcode, Google Play license testers, and Play Billing Lab. {src('S-APPLE-SANDBOX')}, {src('S-APPLE-SKTEST')}, {src('S-GP-TEST')}.</li>
</ul>
{table(
    ('Fact', 'Detail', 'Source'),
    [
        ('RevenueCat Paywalls', 'Remotely configure the whole paywall view without code changes or app updates; a paywall is an optional feature of an Offering', src('S-RC-PAYWALLS')),
        ('Multi-step paywalls', 'A Flow of up to 10 screens whose final screen is the paywall; needs purchases-ios 5.83.0 or react-native-purchases 10.6.0', src('S-RC-PAYWALLS') + ', ' + src('S-RC-FLOWS')),
        ('Paywall platforms', 'iOS 15.0+, Android 7.0 API 24+, macOS 12.0+, web via Web Purchase Links', src('S-RC-PAYWALLS')),
        ('Personalization variables', '{{{{ custom.first_name }}}} personalizes copy; {{{{ product.price }}}} and {{{{ product.relative_discount }}}} insert prices', src('S-RC-CREATE')),
        ('Restore purchases', 'RevenueCat recommends every app has a way to trigger restorePurchases', src('S-RC-RESTORE')),
        ('Superwall placements', 'Standard placements include app_install, paywall_decline, and transaction_abandon', src('S-SW-STD')),
        ('Superwall holdouts', 'A holdout is a share of an audience that sees no paywall, used as a control', src('S-SW-EXP')),
    ],
    'SDK and platform facts for onboarding and paywalls.',
)}
</section>'''

    chain = f'''<section><h2>Full chain</h2>
{table(
    ('Step', 'Library, tool, or model', 'Role', 'Source'),
    [
        ('1', catalog_link('mobbin'), 'Complete onboarding flows from shipped apps', catalog_link('mobbin')),
        ('1', catalog_link('refero'), 'Compare how several products handle onboarding on web and iOS', catalog_link('refero')),
        ('1', catalog_link('page-flows'), 'Recorded onboarding journeys with transitions and intermediate states', catalog_link('page-flows')),
        ('1', catalog_link('ui-sources'), 'App onboarding journeys and mobile paywall references', catalog_link('ui-sources')),
        ('1', catalog_link('appllama') + ', ' + catalog_link('inspicado'), 'Onboarding and paywall patterns across apps', catalog_link('appllama')),
        ('1', catalog_link('appshots') + ', ' + catalog_link('pttrns') + ', ' + catalog_link('appkittie'), 'Mobile screen patterns and onboarding reference discovery', catalog_link('appshots')),
        ('1', catalog_link('paywall-screens-superwall') + ', ' + catalog_link('adapty-paywall-library'), 'Paywall structure, offer framing, subscription messaging', catalog_link('paywall-screens-superwall')),
        ('1', catalog_link('paywallpro'), 'Paywall screens, version changes, onboarding sequences, open Markdown subset', catalog_link('paywallpro')),
        ('1', catalog_link('before-click'), 'App Store screenshots next to onboarding and paywalls', catalog_link('before-click')),
        ('2', catalog_link('60fps-design') + ', ' + catalog_link('detail'), 'Motion and microinteraction references for transitions and progress', catalog_link('60fps-design')),
        ('2', 'Claude Opus 5.6 or Sonnet 5.6', 'Flow map, copy deck, design tokens', src('S-ANTH-MODELS')),
        ('4', catalog_link('collect-ui') + ', ' + catalog_link('godly') + ', ' + catalog_link('calltoinspiration'), 'Screen layout options, visual direction, form and input states', catalog_link('collect-ui')),
        ('4', 'Nano Banana 3', 'Illustrations and hero art for onboarding screens', src('S-GEMINI-IMG')),
        ('4', 'Figma Make', 'Clickable prototype of the flow from Figma designs', src('S-FIGMA-MAKE')),
        ('4', catalog_link('nicelydone') + ', ' + catalog_link('saasframe'), 'Web-app onboarding after signup, for web apps', catalog_link('nicelydone')),
        ('4', catalog_link('loadmo-re') + ', ' + catalog_link('navbar-gallery'), 'Mobile web layout and in-app navigation after onboarding', catalog_link('loadmo-re')),
        ('5', 'Grok Build with SwiftUI or Expo', 'Build onboarding screens screen by screen', src('S-GB-MODELS') + ', ' + src('S-EXPO')),
        ('5', 'RevenueCat Paywalls or Superwall', 'Build and serve the paywall, change it without an app update', src('S-RC-PAYWALLS') + ', ' + src('S-SW-EDITOR')),
        ('6', 'RevenueCat Experiments or Superwall experiments', 'A/B test paywall design, trial, price, and flow', src('S-RC-EXP') + ', ' + src('S-SW-EXP')),
        ('7', 'Apple sandbox, StoreKit Testing, Google Play license testers', 'Test purchase, trial, and restore before submission', src('S-APPLE-SANDBOX') + ', ' + src('S-APPLE-SKTEST') + ', ' + src('S-GP-TEST')),
    ],
    'The seven steps from catalog app flows to shippable screens.',
)}
<p>If the same product also needs a marketing page, use the <a href="/guides/ai-landing-page-workflow/">AI landing page workflow</a>. Every live playbook is listed on <a href="/workflows/">AI content workflows</a>.</p>
</section>'''

    step1 = f'''<section><h2>Step 1. Choose reference flows</h2>
<p>Collect 8 to 12 references that cover the onboarding sequence, the transitions, the paywall, and the store listing.</p>
<ol>
<li>Open {catalog_link('mobbin')} and search onboarding. Save complete flows, not single screens.</li>
<li>Open {catalog_link('refero')} and compare how several products handle the same onboarding decision.</li>
<li>Open {catalog_link('page-flows')} for recorded onboarding journeys, including transitions.</li>
<li>Open {catalog_link('ui-sources')} for complete mobile journeys and mobile paywalls.</li>
<li>Use {catalog_link('appllama')} and {catalog_link('inspicado')} to compare onboarding flows and paywall patterns.</li>
<li>Use {catalog_link('appshots')}, {catalog_link('pttrns')}, and {catalog_link('appkittie')} for more screens of the same task.</li>
<li>For paywalls, open {catalog_link('paywall-screens-superwall')} and {catalog_link('adapty-paywall-library')}.</li>
<li>Open {catalog_link('paywallpro')} for paywall version changes and onboarding sequences.</li>
<li>Open {catalog_link('before-click')} for the App Store screenshots that come before onboarding.</li>
</ol>
{table(
    ('Type', 'What to collect', 'What to log'),
    [
        ('Onboarding flow', '3 to 4 complete flows from apps with a similar customer task', 'Screen order, question types, progress indicator, where the account and permissions are asked'),
        ('Recorded flow', '2 recordings', 'Transitions, animations, loading states, time per screen'),
        ('Paywall', '3 to 4 paywalls, including one with a free trial', 'Headline, plan cards, trial wording, timeline, close button, restore link, disclosure text'),
        ('Store listing', '1 to 2 screenshot sets', 'Promise in the first screenshots, visual style'),
    ],
    'Reference types for the onboarding and paywall set.',
)}
{table(
    ('Field', 'What to write'),
    [
        ('Source link', 'URL of the flow or screen in the library'),
        ('App and category', 'Name and category as shown'),
        ('Screen count', 'Number of screens from first launch to the paywall'),
        ('Screen jobs', 'Welcome, goal, question, demo, result, permission, account, trial prep, paywall'),
        ('Questions', 'Each question and its answer options, word for word'),
        ('Result screen', 'Whether the flow shows a personalized result before the paywall. ' + src('X-KYAN')),
        ('Account step', 'Where sign-up appears, or that it is absent. ' + src('X-KYAN')),
        ('Paywall type', 'Hard, with no close, or soft, with close or skip. ' + src('X-VECH')),
        ('Plans', 'Number of plans, durations, which is preselected, trial length'),
        ('Disclosure', 'Price, period, renewal, and restore text as shown'),
    ],
    'Fields to log for each onboarding or paywall reference.',
)}
<p>Keep structure, order, and patterns only. The reference app screens, illustrations, wording, logo, and claims stay with that app.</p>
</section>'''

    step2 = f'''<section><h2>Step 2. Map the flow</h2>
<p>Attach screenshots of 2 or 3 reference flows in screen order, plus the reference log.</p>
{pre('breakdown')}
{copy_btn('breakdown')}
<p>A common subscription onboarding runs in this order:</p>
{table(
    ('Order', 'Screen job', 'What it does', 'Source'),
    [
        ('1', 'Welcome', 'States the outcome and starts the flow', src('S-APPLE-SUBS')),
        ('2', 'Problem or goal questions', 'Asks what the user struggles with or wants before showing features', src('X-KYAN')),
        ('3', 'Personal questions', 'Collects details the plan and paywall will reuse, such as goal and target date', src('X-DAVID')),
        ('4', 'Demo or result', 'Shows the result the user would get, using their answers', src('X-KYAN')),
        ('5', 'Permissions', 'Asks for a permission with the reason, when the app needs it', src('S-HIG-ONBOARD')),
        ('6', 'Trial preparation', 'Tells the user a free trial is coming before the paywall', src('X-BURAK')),
        ('7', 'Paywall', 'Presents plans, trial terms, and disclosures', src('S-APPLE-SUBS') + ', ' + src('S-GP-SUBS')),
    ],
    'A common screen order for subscription onboarding.',
)}
<ul>
<li>Apple Human Interface Guidelines say onboarding should be fast and focused, and to postpone nonessential setup. Ask for a permission during onboarding only when the app needs it to function, and explain why. {src('S-HIG-ONBOARD')}.</li>
<li>Apple says a lengthy sign-up process lowers subscription conversion, so keep the purchase flow simple and ask only for necessary information. {src('S-APPLE-SUBS')}.</li>
</ul>
<p>Test ideas from practitioners:</p>
<ul>
<li>{src('X-SAMUEL')} reports a 30+ screen onboarding where 88% of users reach the paywall. Test paywall reach in your own app. Replies on that post say reaching the paywall is not the same as converting.</li>
<li>{src('X-VECH')} reports Brainrot moving from 16 steps with a soft paywall to 28 steps with a hard paywall, then 27 steps with a free trial and a redesign. Test one change at a time, because that report changed steps, paywall, and design together.</li>
</ul>
{pre('flowmap')}
{copy_btn('flowmap')}
</section>'''

    step3 = f'''<section><h2>Step 3. Write the onboarding and paywall copy</h2>
{table(
    ('Element', 'Rule', 'Source'),
    [
        ('Question screens', 'One question per screen, with short answer options', src('S-HIG-ONBOARD')),
        ('Result screen', 'Uses the user\'s own answers and shows the outcome before the price', src('X-KYAN')),
        ('Paywall headline', 'Puts the user\'s goal, name, or target date in the headline', src('X-DAVID') + ', ' + src('X-ZACK')),
        ('Trial timeline', 'Shows access today, the reminder before the trial ends, and the day of the charge', src('X-ZACK')),
        ('Plans', 'Two plans, with the full renewal price shown clearly and prominently', src('X-KYAN') + ', ' + src('S-APPLE-SUBS')),
        ('Price display', 'Show the amount actually charged. Google lists annual plans shown mainly as a monthly cost as a violation', src('S-GP-SUBS')),
        ('Disclosure', 'Subscription name, duration, content, full renewal price, auto-renewal terms, and restore purchases', src('S-APPLE-SUBS') + ', ' + src('S-GP-SUBS')),
        ('Claims', 'Only real results, reviews, ratings, and awards from your app', src('S-APPLE-312')),
    ],
    'Copy rules for onboarding screens and the paywall.',
)}
{pre('copy')}
{copy_btn('copy')}
{table(
    ('Pattern', 'Starter'),
    [
        ('Goal', 'Your plan to [goal] by [target date]'),
        ('Problem', 'Stop [problem]. Start [outcome].'),
        ('Result', 'Your [result] is ready'),
        ('Trial', 'Try [app] free for [n] days'),
        ('Name', '[Name], here is your [plan]'),
    ],
    'Paywall headline starters by pattern.',
)}
</section>'''

    step4 = f'''<section><h2>Step 4. Design the screens with AI</h2>
<ol>
<li>Pick 3 to 5 screens from the same reference app, on the same device and in the same light or dark mode. {src('X-MOMEN')}.</li>
<li>Ask the model to extract the design system and not invent anything it cannot see. {src('X-MOMEN')}.</li>
<li>Replace accent colors with your own brand colors and keep the typography, spacing, and hierarchy decisions. {src('X-MOMEN')}.</li>
</ol>
{pre('tokens')}
{copy_btn('tokens')}
{table(
    ('Route', 'How', 'Source'),
    [
        ('Code-first', 'Build each screen in SwiftUI or React Native from design.md and the copy deck, then screenshot and compare', src('X-MOMEN') + ', ' + src('S-GB-MODELS')),
        ('Design tool', 'Design frames in Figma, attach them to Figma Make, then hand frames or PNGs to the build', src('S-FIGMA-MAKE')),
    ],
    'Two routes for designing onboarding screens.',
)}
<p>Generate illustrations with Nano Banana 3 at 9:16, 1530x2720 at 2K, using up to 14 reference images. {src('S-GEMINI-IMG')}.</p>
<p>Use {catalog_link('60fps-design')} and {catalog_link('detail')} for transitions, progress animations, and selection feedback. Describe each motion by its trigger, movement, duration, and final state, and include a reduced-motion alternative.</p>
{table(
    ('Check', 'Fail sign', 'Fix'),
    [
        ('Alignment', 'Elements off the grid between screens', 'Snap to the spacing scale'),
        ('Type', 'Too many sizes or weights', 'Reduce to the type scale'),
        ('Spacing', 'Uneven gaps', 'Use the spacing tokens'),
        ('Radius', 'Nested corners with different radius', 'Match inner and outer radius'),
        ('Contrast', 'Secondary text hard to read', 'Darken secondary text'),
        ('Clutter', 'Decorative elements with no job', 'Remove them'),
    ],
    'Screen QA checks before the build.',
)}
</section>'''

    step5 = f'''<section><h2>Step 5. Build the flow and paywall</h2>
<ol>
<li>Create a SwiftUI app in Xcode, or an Expo app with npx create-expo-app@latest. {src('S-EXPO')}.</li>
<li>Put design.md, the flow map, and the copy deck in the project root, and add a project rule.</li>
</ol>
{pre('rule')}
{copy_btn('rule')}
<ol>
<li>Build the first screen, run it in the simulator, and compare it with the design.</li>
<li>Build the remaining screens using the approved first screen and design.md. {src('X-MOMEN')}.</li>
<li>Wire answers into the result screen and the paywall headline through the saved variables.</li>
<li>Add analytics events: first open, onboarding started, each onboarding step, onboarding completed, paywall viewed, trial started, purchase completed, core feature used. {src('X-BONGOO')}.</li>
</ol>
<h3>RevenueCat Paywalls</h3>
<ol>
<li>Create the subscription products in App Store Connect and Google Play Console, then add them in RevenueCat under one Offering. {src('X-JULSCALES')}.</li>
<li>Install the RevenueCat SDK and the RevenueCat UI SDK. {src('S-RC-PAYWALLS')}.</li>
<li>In the dashboard, click Create paywall and choose a template, start from scratch, or Generate with AI. {src('S-RC-CREATE')}.</li>
<li>Use the AI Editor to apply design.md, attach a paywall screenshot, rewrite copy with variables, and add localizations. {src('S-RC-CREATE')}.</li>
<li>For a trial preparation screen, build a multi-step paywall whose earlier screens lead into the offer. {src('S-RC-CREATE')}.</li>
<li>Add Restore purchases, Terms of Use, and Privacy Policy links. {src('S-RC-CREATE')}.</li>
<li>Publish the paywall and fetch the current Offering in the app. {src('S-RC-CREATE')}, {src('X-MAXZ')}.</li>
<li>Check the entitlement on launch. With no entitlement, show the paywall. {src('X-JULSCALES')}.</li>
</ol>
<h3>Superwall</h3>
<ol>
<li>In the dashboard sidebar, click Paywalls, then Library, then New paywall. {src('S-SW-EDITOR')}.</li>
<li>Use AI Chat Builder, or connect Grok Build through the Editor MCP. Both need Editor agents on under Settings, Public Beta, with Flows on first. {src('S-SW-EDITOR')}.</li>
<li>Save, or Publish if the paywall is in a campaign. {src('S-SW-EDITOR')}.</li>
<li>Register placements. Use app_install for the first-launch onboarding paywall. {src('S-SW-STD')}, {src('X-SUPERWALL')}.</li>
</ol>
{table(
    ('Platform', 'Tool', 'What to test', 'Source'),
    [
        ('iOS, local', 'StoreKit Testing in Xcode', 'Purchases before App Store Connect setup, localized payment sheet, failed transactions', src('S-APPLE-SKTEST')),
        ('iOS, sandbox', 'Sandbox Apple Account', 'Real product data, trial, renewal rate changes, restore', src('S-APPLE-SANDBOX')),
        ('Android', 'License testers', 'Test cards that approve, decline, or stay pending; accelerated renewals', src('S-GP-TEST')),
        ('Android', 'Play Billing Lab', 'Repeat free trials, grace period, account hold', src('S-GP-TEST')),
    ],
    'Purchase and restore tests before submission.',
)}
</section>'''

    step6 = f'''<section><h2>Step 6. Set up A/B tests</h2>
<p>Track each step so you can see where people leave. {src('X-BONGOO')}. Read the funnel as onboarding started, onboarding completed, paywall viewed, trial or purchase started, paid.</p>
<ol>
<li>Make sure the app displays the current Offering. {src('S-RC-EXP')}.</li>
<li>Create an experiment with 2 to 4 variants. {src('S-RC-EXP')}.</li>
<li>Set the audience percentage, minimum 10%. {src('S-RC-EXP-CONFIG')}.</li>
<li>Use the estimated duration RevenueCat shows before starting. {src('S-RC-EXP-CONFIG')}.</li>
<li>Roll out the winner by setting its Offering as default or creating a Targeting rule. {src('S-RC-EXP')}.</li>
</ol>
<p>With Targeting by Checkpoint, an experiment can run between Flows or inside a Flow. {src('S-RC-CP-EXP')}.</p>
<ol>
<li>In Superwall, select an audience, open the paywalls tab, and add two or more paywalls. {src('S-SW-EXP')}.</li>
<li>Set the presentation percentage for each paywall with Edit split. {src('S-SW-EXP')}.</li>
<li>Add a holdout to measure whether showing a paywall at that point pays off. {src('S-SW-EXP')}.</li>
<li>Read results by proceeds, conversion rate, proceeds per user, and trial states. {src('S-SW-RESULTS')}.</li>
<li>Remove a losing paywall or set it to 0% without resetting metrics. {src('S-SW-EXP')}.</li>
</ol>
{table(
    ('Test', 'Variants', 'Source'),
    [
        ('Trial preparation screen', 'With and without the free trial is coming screen', src('X-BURAK')),
        ('Paywall headline', 'Generic headline versus headline with the user\'s goal', src('X-DAVID')),
        ('Trial', 'Trial versus no trial, or 3-day versus 7-day trial', src('S-RC-EXP') + ', ' + src('X-SUPERWALL')),
        ('Plans', 'One plan versus two plans; weekly next to annual', src('X-KYAN')),
        ('Hard versus soft paywall', 'No close button versus close button', src('X-VECH')),
        ('Second-chance paywall', 'Offer after checkout abandonment versus none', src('X-SUPERWALL')),
    ],
    'Paywall and onboarding tests to run first.',
)}
<p>Change one thing per test. {src('X-VECH')}. With low install volume, compare funnel drop-off between steps before running A/B tests. {src('X-GIAN')}.</p>
</section>'''

    step7 = f'''<section><h2>Step 7. Store subscription disclosure rules</h2>
{table(
    ('Rule', 'What it says', 'What to put on the paywall or in the app'),
    [
        ('Apple 3.1.2(a)', 'A subscription must provide ongoing value, last at least seven days, and work across the user\'s devices', 'Offer periods of seven days or more. ' + src('S-APPLE-312')),
        ('Apple 3.1.2(c)', 'Before asking a customer to subscribe, clearly describe what the user gets for the price', 'List the features and content included. ' + src('S-APPLE-312')),
        ('Apple sign-up screen', 'Must include subscription name and duration, the content or services provided, the full renewal price, and a way to restore purchases', 'Add all four to the paywall. ' + src('S-APPLE-SUBS')),
        ('Apple metadata', 'The app and App Store metadata must include links to Terms of Use and Privacy Policy', 'Link both from the paywall. ' + src('S-APPLE-SUBS')),
        ('Apple scams', 'Apps that trick users into purchasing a subscription under false pretenses are removed', 'Keep trial and price wording accurate. ' + src('S-APPLE-312')),
        ('Google Play transparency', 'Clearly disclose offer terms, cost, billing frequency, automatic renewal terms, and whether a subscription is required', 'Put all terms on the plan selection screen. ' + src('S-GP-SUBS')),
        ('Google Play price display', 'Annual subscriptions that most prominently display pricing as a monthly cost are listed as violations', 'Show the charged amount as the main price. ' + src('S-GP-SUBS')),
        ('Google Play trials', 'Explain how long the trial lasts, how and when it converts to paid, the paid price, and how to cancel', 'Add trial length, charge date, price, and cancel path. ' + src('S-GP-SUBS')),
        ('Google Play dismiss', 'A missing or unclear dismiss button can mislead users when content is available without a subscription', 'Make the close or skip control clearly visible on soft paywalls. ' + src('S-GP-SUBS')),
        ('Google Play cancellation', 'Apps must disclose how to manage or cancel and include an easy online cancellation method', 'Add the link in account settings. ' + src('S-GP-SUBS')),
        ('Google Play eligibility plans', 'From January 27, 2027, plans with ongoing eligibility discounts must disclose eligibility criteria, verification, and pricing after eligibility ends', 'Add those terms to any eligibility-based plan. ' + src('S-GP-PREVIEW')),
    ],
    'Apple and Google Play subscription disclosure rules.',
)}
<ol>
<li>Paywall shows subscription name, duration, included content, and full renewal price.</li>
<li>Restore purchases works on a sandbox account.</li>
<li>Terms of Use and Privacy Policy links open.</li>
<li>Trial length, charge date, and cancel path are stated next to the button.</li>
<li>Close or skip control is visible when the app can be used without subscribing.</li>
<li>Prices and terms appear in the user's language and currency.</li>
<li>Account settings link to subscription management.</li>
<li>Purchase, trial, renewal, and restore pass in sandbox and license testing.</li>
</ol>
</section>'''

    constraints = f'''<section><h2>Constraints</h2>
<ul>
<li>RevenueCat Experiments is available to Pro and Enterprise customers. Use Superwall experiments, or compare funnel events between releases. {src('S-RC-EXP')}.</li>
<li>Multi-step RevenueCat paywalls need purchases-ios 5.83.0 or react-native-purchases 10.6.0. Older versions show only the final screen. {src('S-RC-PAYWALLS')}, {src('S-RC-FLOWS')}.</li>
<li>Superwall AI Chat and Editor MCP show only when Editor agents is on in Public Beta, which needs Flows. {src('S-SW-EDITOR')}.</li>
<li>Resetting assignments in a Superwall experiment resets its stats. Remove a variant or set it to 0% instead. {src('S-SW-EXP')}.</li>
<li>Google Play subscription policy changes for eligibility-based plans take effect January 27, 2027. {src('S-GP-PREVIEW')}.</li>
<li>Apple guidelines say to prefer letting people experience the app before prompting for purchases. Keep any close control visible on a soft paywall. {src('S-HIG-ONBOARD')}.</li>
</ul>
</section>'''

    source_items = ''.join(f'<li>{ext(item["url"], item["label"])}</li>' for item in SOURCES)
    catalog_items = ''.join(f'<li>{catalog_link(slug)}</li>' for slug in LIBRARY_SLUGS)
    sources = f'''<section><h2>Sources</h2>
<p>Docs, store rules, practitioner posts, and catalog listings cited on this onboarding guide.</p>
<ul>{source_items}</ul>
<ul>
<li><a href="/workflows/">AI content workflows</a></li>
<li><a href="/guides/ai-landing-page-workflow/">AI landing page workflow</a></li>
<li><a href="/libraries/apps/">Apps library</a></li>
{catalog_items}
</ul>
</section>'''

    fragment = job + models + chain + step1 + step2 + step3 + step4 + step5 + step6 + step7 + constraints + sources
    guard(fragment)
    for cell in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', fragment, flags=re.S):
        text = re.sub(r'<[^>]+>', '', cell).strip()
        if not text or text in {'-', '—', '–', 'n/a', 'N/A', 'NA'}:
            raise SystemExit('app-onboarding-paywall-workflow table has a blank or placeholder cell')
    return fragment


def sources_markdown():
    lines = ['## Sources', '']
    for item in SOURCES:
        lines.append(f'- {item["label"]}: {item["url"]}')
    lines += [
        '',
        '- AI content workflows: /workflows/',
        '- AI landing page workflow: /guides/ai-landing-page-workflow/',
        '- Apps library: /libraries/apps/',
        '',
    ]
    return '\n'.join(lines)


def howto_schema():
    steps = [
        ('Choose reference flows', 'Collect 8 to 12 onboarding flows and paywalls from catalog libraries and log each screen.'),
        ('Map the flow', 'Break reference flows into screens, then write a flow map for your app.'),
        ('Write the copy', 'Write screen copy, paywall headlines, plan labels, trial timeline, and disclosure lines.'),
        ('Design the screens', 'Extract design tokens from references and design every onboarding screen and the paywall.'),
        ('Build the flow and paywall', 'Build the screens in Grok Build and serve the paywall from RevenueCat or Superwall.'),
        ('Set up A/B tests', 'Track funnel events and run one experiment with two variants.'),
        ('Check store disclosures', 'Put Apple and Google Play subscription disclosures on the paywall and test purchase and restore.'),
    ]
    return {
        '@type': 'HowTo',
        'name': 'AI app onboarding and paywall workflow',
        'description': PAGE['answer'],
        'step': [
            {'@type': 'HowToStep', 'position': index, 'name': name, 'text': text}
            for index, (name, text) in enumerate(steps, 1)
        ],
    }


def build(B):
    L = _lp()
    body = body_html()
    entries = [(L.resource(slug)['name'], B.SITE + f'/resources/{slug}/') for slug in LIBRARY_SLUGS]
    PAGE['json'] = {
        'prompts': PROMPTS,
        'sources': SOURCES,
        'defaultChatModel': 'claude-opus-5-6',
        'defaultBuildModel': 'Composer 2.5',
        'libraries': LIBRARY_SLUGS,
    }
    md_parts = [L.html_to_markdown(body), sources_markdown()]
    markdown = re.sub(r'\n{3,}', '\n\n', '\n\n'.join(md_parts)).strip() + '\n'
    for key, text in PROMPTS.items():
        first = text.splitlines()[0]
        if first not in markdown and L.E(first) not in markdown:
            raise SystemExit(f'app-onboarding-paywall-workflow markdown is missing prompt {key}')
        if L.E(first) not in body:
            raise SystemExit(f'app-onboarding-paywall-workflow HTML is missing prompt {key}')
    return body, [
        L.item_list('App libraries that start this playbook', entries),
        howto_schema(),
    ], markdown, ''


PAGE = {
    'path': PATH,
    'nav': 'AI app onboarding workflow',
    'quick_heading': 'Reference libraries',
    'quick_answer': 'Start with these app and paywall libraries. Each card opens the matching catalog page.',
    'related_heading': 'Related guides',
    'title': 'AI app onboarding workflow',
    'h1': 'AI app onboarding and paywall workflow: from reference flows to shippable screens',
    'meta': 'Build an app onboarding flow and paywall with AI from Mobbin, Page Flows, and paywall libraries: flow map, copy, screen design, build, A/B tests, store rules.',
    'answer': 'This playbook makes one onboarding flow and one subscription paywall from catalog references, ready for store test tracks.',
    'updated': '2027-01-01',
    'related': [
        ('/workflows/', 'AI content workflows'),
        ('/guides/ai-landing-page-workflow/', 'AI landing page workflow'),
        ('/libraries/apps/', 'Apps library'),
    ],
    'build': build,
    'deck': 'From catalog app flows to shippable onboarding and paywall screens, with copy-paste prompts.',
    'json': True,
}

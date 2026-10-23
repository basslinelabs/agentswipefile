# GoDaddy connection

The purchased `agentswipefile.com` domain is attached to Netlify site `dda58790-b835-43e6-acff-dab89a38211a`. `www.agentswipefile.com` is an alias. Keep GoDaddy's existing nameservers.

In GoDaddy: My Products → agentswipefile.com → DNS → Manage DNS.

| Type | Name | Value | TTL |
| --- | --- | --- | --- |
| A | @ | 75.2.60.5 | 1 hour |
| CNAME | www | agentswipefile.netlify.app | 1 hour |

Replace the parking A records for `@`: `3.33.130.190` and `15.197.148.33`. Do not leave them alongside the Netlify A record. Edit an existing `www` record rather than adding a second CNAME. Leave email MX/TXT records unchanged.

The latest public DNS check on October 21, 2026 saw all three A records and the correct `www` CNAME. At that check the custom domain had not received its HTTPS certificate. The Netlify address continued serving the published skill page successfully.

After only `75.2.60.5` remains visible for the apex, verify DNS and HTTPS in Netlify Domain management. Check both the apex and www. The build already uses `https://agentswipefile.com` for canonical URLs, schema, sitemap, Markdown and the agent catalog.

Official reference: https://docs.netlify.com/manage/domains/configure-domains/configure-external-dns/

## Final verification

GoDaddy authoritative DNS and Cloudflare now return only 75.2.60.5 for the apex. The www CNAME remains agentswipefile.netlify.app. A managed certificate is issued; HTTPS for the apex, www redirect, catalog and skill page was checked successfully on October 21, 2026.

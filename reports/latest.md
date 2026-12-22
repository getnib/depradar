# DepRadar report

> Weekly dependency risk, security-advisory and release digest. Generated from live `api.github.com` data at 2026-12-22T02:41:11Z.

**Summary:** 9 packages/repos checked · 87 advisories found (critical: 2, high: 28, medium: 53, low: 4) · 0 errors · 3 workflow `uses:` refs across 2 actions (3 not pinned to a commit SHA, 3 behind latest major)

## Security advisories

| Package | Ecosystem | Severity | Advisory | Summary | Published | Fixed version |
|---|---|---|---|---|---|---|
| `lodash` | npm | **CRITICAL** | [GHSA-jf85-cpcp-j695](https://github.com/advisories/GHSA-jf85-cpcp-j695) / CVE-2019-10744 | Prototype Pollution in lodash | 2019-07-10 | `4.17.12` |
| `urllib3` | pip | **CRITICAL** | [GHSA-www2-v7xj-xrc6](https://github.com/advisories/GHSA-www2-v7xj-xrc6) / CVE-2018-20060 | Exposure of Sensitive Information to an Unauthorized Actor in urllib3 | 2018-12-12 | `1.23` |
| `axios` | npm | **HIGH** | [GHSA-m8m8-qj5v-23w3](https://github.com/advisories/GHSA-m8m8-qj5v-23w3) / CVE-2026-101905 | Axios: Node HTTP adapter prototype-pollution gadget allows request socket hijack via inherited createConnecti… | 2026-09-30 | `1.20.0` |
| `axios` | npm | **HIGH** | [GHSA-r4gj-5m52-g5wh](https://github.com/advisories/GHSA-r4gj-5m52-g5wh) / CVE-2026-101907 | Axios: maxRedirects: 0 is not enforced by the fetch adapter, allowing redirect-based SSRF | 2026-09-30 | `1.20.0` |
| `axios` | npm | **HIGH** | [GHSA-c29m-xwm3-cm6r](https://github.com/advisories/GHSA-c29m-xwm3-cm6r) / CVE-2026-101903 | Axios: ReDoS in fromDataURI data: URL parser freezes the Node event loop (DoS) | 2026-09-30 | `1.20.0` |
| `axios` | npm | **HIGH** | [GHSA-mghh-pgcx-3jjj](https://github.com/advisories/GHSA-mghh-pgcx-3jjj) / CVE-2026-101906 | Axios: ReDoS (O(N²)) in shouldBypassProxy host normalization, reachable via untrusted redirect Location | 2026-09-30 | `1.20.0` |
| `axios` | npm | **HIGH** | [GHSA-x97p-jq2g-jp4f](https://github.com/advisories/GHSA-x97p-jq2g-jp4f) / CVE-2026-101909 | Axios: Prototype Pollution Gadget in axios toFormData Options | 2026-09-30 | `0.34.0` |
| `axios` | npm | **HIGH** | [GHSA-3pq3-5fj3-cg6v](https://github.com/advisories/GHSA-3pq3-5fj3-cg6v) / CVE-2026-101898 | Axios: HTTP/2 adapter bypasses configured DNS lookup and proxy controls | 2026-09-30 | `1.20.0` |
| `axios` | npm | **HIGH** | [GHSA-542g-h47m-68v8](https://github.com/advisories/GHSA-542g-h47m-68v8) / CVE-2026-101901 | Axios: Denial of Service via Unhandled 'error' Event in HTTP/2 ClientHttp2Session Initialization | 2026-09-30 | `1.20.0` |
| `urllib3` | pip | **HIGH** | [GHSA-vxq7-64xx-v4gw](https://github.com/advisories/GHSA-vxq7-64xx-v4gw) / CVE-2026-97689 | urllib3: HTTPResponse.stream()/read_chunked() buffers an unbounded chunk-size line into memory | 2026-09-30 | `2.8.0` |
| `urllib3` | pip | **HIGH** | [GHSA-8988-9cw3-xx77](https://github.com/advisories/GHSA-8988-9cw3-xx77) / CVE-2026-97687 | urllib3: HTTPS proxy TLS configuration may be ignored or overridden | 2026-09-30 | `2.8.0` |
| `axios` | npm | **HIGH** | [GHSA-68jp-44vc-2x5h](https://github.com/advisories/GHSA-68jp-44vc-2x5h) | Duplicate Advisory: Axios Node HTTP adapter can use an inherited proxy after interceptor config cloning | 2026-08-01 | none published yet |
| `axios` | npm | **HIGH** | [GHSA-gcfj-64vw-6mp9](https://github.com/advisories/GHSA-gcfj-64vw-6mp9) / CVE-2026-67320 | Axios Node HTTP adapter can use an inherited proxy after interceptor config cloning | 2026-07-20 | `0.33.0` |
| `urllib3` | pip | **HIGH** | [GHSA-mf9v-mfxr-j63j](https://github.com/advisories/GHSA-mf9v-mfxr-j63j) / CVE-2026-44432 | urllib3: Decompression-bomb safeguards bypassed in parts of the streaming API | 2026-05-11 | `2.7.0` |
| `urllib3` | pip | **HIGH** | [GHSA-qccp-gfcp-xxvc](https://github.com/advisories/GHSA-qccp-gfcp-xxvc) / CVE-2026-44431 | urllib3: Sensitive headers forwarded across origins in proxied low-level redirects | 2026-05-11 | `2.7.0` |
| `lodash` | npm | **HIGH** | [GHSA-r5fr-rjxr-66jc](https://github.com/advisories/GHSA-r5fr-rjxr-66jc) / CVE-2026-4800 | lodash vulnerable to Code Injection via `_.template` imports key names | 2026-04-01 | `4.18.0` |
| `urllib3` | pip | **HIGH** | [GHSA-38jv-5279-wg99](https://github.com/advisories/GHSA-38jv-5279-wg99) / CVE-2026-21441 | Decompression-bomb safeguards bypassed when following HTTP redirects (streaming API) | 2026-01-07 | `2.6.3` |
| `urllib3` | pip | **HIGH** | [GHSA-2xpw-w6gg-jr37](https://github.com/advisories/GHSA-2xpw-w6gg-jr37) / CVE-2025-66471 | urllib3 streaming API improperly handles highly compressed data | 2025-12-05 | `2.6.0` |
| `urllib3` | pip | **HIGH** | [GHSA-gm62-xv2j-4w53](https://github.com/advisories/GHSA-gm62-xv2j-4w53) / CVE-2025-66418 | urllib3 allows an unbounded number of links in the decompression chain | 2025-12-05 | `2.6.0` |
| `urllib3` | pip | **HIGH** | [GHSA-v845-jxx5-vc9f](https://github.com/advisories/GHSA-v845-jxx5-vc9f) / CVE-2023-43804 | `Cookie` HTTP header isn't stripped on cross-origin redirects | 2023-10-02 | `2.0.6` |
| `jinja2` | pip | **HIGH** | [GHSA-8r7q-cvjq-x353](https://github.com/advisories/GHSA-8r7q-cvjq-x353) / CVE-2014-1402 | Incorrect Privilege Assignment in Jinja2 | 2022-05-14 | `2.7.2` |
| `urllib3` | pip | **HIGH** | [GHSA-q2q7-5pp4-w6pg](https://github.com/advisories/GHSA-q2q7-5pp4-w6pg) / CVE-2021-33503 | Catastrophic backtracking in URL authority parser when passed URL containing many @ characters | 2021-06-01 | `1.26.5` |
| `lodash` | npm | **HIGH** | [GHSA-35jh-r3h4-6jhm](https://github.com/advisories/GHSA-35jh-r3h4-6jhm) / CVE-2021-23337 | Command Injection in lodash | 2021-05-06 | `4.17.21` |
| `urllib3` | pip | **HIGH** | [GHSA-hmv2-79q8-fv6g](https://github.com/advisories/GHSA-hmv2-79q8-fv6g) / CVE-2020-7212 | Uncontrolled Resource Consumption in urllib3 | 2021-04-30 | `1.25.8` |
| `lodash` | npm | **HIGH** | [GHSA-p6mc-m468-83gw](https://github.com/advisories/GHSA-p6mc-m468-83gw) / CVE-2020-8203 | Prototype Pollution in lodash | 2020-07-15 | `4.17.19` |
| `urllib3` | pip | **HIGH** | [GHSA-mh33-7rrq-662w](https://github.com/advisories/GHSA-mh33-7rrq-662w) / CVE-2019-11324 | Improper Certificate Validation in urllib3 | 2019-04-19 | `1.24.2` |
| `jinja2` | pip | **HIGH** | [GHSA-462w-v97r-4m45](https://github.com/advisories/GHSA-462w-v97r-4m45) / CVE-2019-10906 | Jinja2 sandbox escape via string formatting | 2019-04-10 | `2.10.1` |
| `jinja2` | pip | **HIGH** | [GHSA-hj2j-77xm-mc5v](https://github.com/advisories/GHSA-hj2j-77xm-mc5v) / CVE-2016-10745 | Jinja2 sandbox escape vulnerability | 2019-04-10 | `2.8.1` |
| `lodash` | npm | **HIGH** | [GHSA-4xc9-xhrj-v574](https://github.com/advisories/GHSA-4xc9-xhrj-v574) / CVE-2018-16487 | Prototype Pollution in lodash | 2019-02-07 | `4.17.11` |
| `requests` | pip | **HIGH** | [GHSA-x84v-xcm2-53pg](https://github.com/advisories/GHSA-x84v-xcm2-53pg) / CVE-2018-18074 | Insufficiently Protected Credentials in Requests | 2018-10-29 | `2.20.0` |
| `axios` | npm | medium | [GHSA-j8rh-479h-cp32](https://github.com/advisories/GHSA-j8rh-479h-cp32) / CVE-2026-101904 | Axios: Header Injection via Inherited headers After Minimal Interceptor | 2026-09-30 | `1.20.0` |
| `axios` | npm | medium | [GHSA-4hqw-qxg8-jxx2](https://github.com/advisories/GHSA-4hqw-qxg8-jxx2) / CVE-2026-101900 | Axios: Fetch Adapter Header Injection via Inherited FormData getHeaders | 2026-09-30 | `1.20.0` |
| `axios` | npm | medium | [GHSA-44g4-m2mj-wpvx](https://github.com/advisories/GHSA-44g4-m2mj-wpvx) / CVE-2026-101899 | Axios: CIDR-form NO_PROXY entries are ignored, causing proxy exclusion bypass for internal IP ranges | 2026-09-30 | `1.20.0` |
| `axios` | npm | medium | [GHSA-vh66-26gq-q6x8](https://github.com/advisories/GHSA-vh66-26gq-q6x8) / CVE-2026-101908 | Axios: Prototype pollution gadget in fetch adapter can alter outbound requests | 2026-09-30 | `1.20.0` |
| `axios` | npm | medium | [GHSA-9fr6-4gfg-395g](https://github.com/advisories/GHSA-9fr6-4gfg-395g) / CVE-2026-101902 | Axios: Prototype-Pollution Gadget in the Default Instance Allows Inherited Object.prototype.method to Overrid… | 2026-09-30 | `0.34.0` |
| `urllib3` | pip | medium | [GHSA-gh4c-6fx4-qh6g](https://github.com/advisories/GHSA-gh4c-6fx4-qh6g) / CVE-2026-97688 | urllib3: Chunked Deflate streaming can enter an infinite loop | 2026-09-30 | `2.8.0` |
| `axios` | npm | medium | [GHSA-3mcp-22mf-vrw3](https://github.com/advisories/GHSA-3mcp-22mf-vrw3) | Duplicate Advisory: Axios form serializer maxDepth bypass via {} metatoken | 2026-08-01 | none published yet |
| `axios` | npm | medium | [GHSA-9wx3-p993-35vp](https://github.com/advisories/GHSA-9wx3-p993-35vp) | Duplicate Advisory: Axios: Nested axios option objects can consume polluted prototype values | 2026-08-01 | none published yet |
| `axios` | npm | medium | [GHSA-38gx-cfqf-f652](https://github.com/advisories/GHSA-38gx-cfqf-f652) | Duplicate Advisory: Axios: Prototype pollution auth subfields can inject Basic auth | 2026-08-01 | none published yet |
| `axios` | npm | medium | [GHSA-f2r5-pqh9-r8f8](https://github.com/advisories/GHSA-f2r5-pqh9-r8f8) | Duplicate Advisory: Axios: Prototype pollution gadgets can alter axios request construction | 2026-08-01 | none published yet |
| `axios` | npm | medium | [GHSA-6hqm-hm2v-3p2p](https://github.com/advisories/GHSA-6hqm-hm2v-3p2p) | Duplicate Advisory: Axios: NO_PROXY bypass for 0.0.0.0 local addresses in axios | 2026-08-01 | none published yet |
| `axios` | npm | medium | [GHSA-fqj3-h9pc-443h](https://github.com/advisories/GHSA-fqj3-h9pc-443h) | Duplicate Advisory: Axios: HTTP/2 streamed uploads bypass `maxBodyLength` | 2026-08-01 | none published yet |
| `axios` | npm | medium | [GHSA-39j5-w47m-2gmv](https://github.com/advisories/GHSA-39j5-w47m-2gmv) | Duplicate Advisory: Axios: Fetch adapter `ReadableStream` uploads bypass `maxBodyLength` | 2026-08-01 | none published yet |
| `axios` | npm | medium | [GHSA-4ww2-rjh2-xpv9](https://github.com/advisories/GHSA-4ww2-rjh2-xpv9) | Duplicate Advisory: Axios: Deep formToJSON Key Recursion Can Cause Denial of Service | 2026-08-01 | none published yet |
| `axios` | npm | medium | [GHSA-fq2j-3j99-rx65](https://github.com/advisories/GHSA-fq2j-3j99-rx65) | Duplicate Advisory: Axios: Excessive recursion in formDataToJSON can cause denial of service | 2026-08-01 | none published yet |
| `axios` | npm | medium | [GHSA-hcpx-6fm6-wx23](https://github.com/advisories/GHSA-hcpx-6fm6-wx23) / CVE-2026-67321 | Axios form serializer maxDepth bypass via {} metatoken | 2026-07-20 | `0.33.0` |
| `axios` | npm | medium | [GHSA-7q8q-rj6j-mhjq](https://github.com/advisories/GHSA-7q8q-rj6j-mhjq) / CVE-2026-67319 | Axios: Nested axios option objects can consume polluted prototype values | 2026-07-20 | `0.33.0` |
| `axios` | npm | medium | [GHSA-mwf2-3pr3-8698](https://github.com/advisories/GHSA-mwf2-3pr3-8698) / CVE-2026-67318 | Axios: HTTP/2 streamed uploads bypass `maxBodyLength` | 2026-07-20 | `1.18.0` |
| `axios` | npm | medium | [GHSA-jqh4-m9w3-8hp9](https://github.com/advisories/GHSA-jqh4-m9w3-8hp9) / CVE-2026-67317 | Axios: Fetch adapter `ReadableStream` uploads bypass `maxBodyLength` | 2026-07-20 | `1.18.0` |
| `axios` | npm | medium | [GHSA-mmx7-hfxf-jppx](https://github.com/advisories/GHSA-mmx7-hfxf-jppx) / CVE-2026-67316 | Axios: Prototype pollution gadgets can alter axios request construction | 2026-07-20 | `1.18.0` |
| `axios` | npm | medium | [GHSA-f4gw-2p7v-4548](https://github.com/advisories/GHSA-f4gw-2p7v-4548) / CVE-2026-67315 | Axios: NO_PROXY bypass for 0.0.0.0 local addresses in axios | 2026-07-20 | `1.18.0` |
| `axios` | npm | medium | [GHSA-42h9-826w-cgv3](https://github.com/advisories/GHSA-42h9-826w-cgv3) / CVE-2026-67313 | Axios: Excessive recursion in formDataToJSON can cause denial of service | 2026-07-20 | `0.33.0` |
| `lodash` | npm | medium | [GHSA-f23m-r3pf-42rh](https://github.com/advisories/GHSA-f23m-r3pf-42rh) / CVE-2026-2950 | lodash vulnerable to prototype pollution via array-path bypass in `_.unset`, `_.omit`, and `_.pullAt | 2026-04-01 | `4.18.1` |
| `requests` | pip | medium | [GHSA-gc5v-m9x4-r6x2](https://github.com/advisories/GHSA-gc5v-m9x4-r6x2) / CVE-2026-25645 | Requests has Insecure Temp File Reuse in its extract_zipped_paths() utility function | 2026-03-25 | `2.33.0` |
| `lodash` | npm | medium | [GHSA-xxjr-mmjv-4gpg](https://github.com/advisories/GHSA-xxjr-mmjv-4gpg) / CVE-2025-13465 | Lodash has Prototype Pollution Vulnerability in `_.unset`, `_.omit`, and `_.pullAt` functions | 2026-01-21 | `4.17.23` |
| `urllib3` | pip | medium | [GHSA-48p4-8xcf-vxj5](https://github.com/advisories/GHSA-48p4-8xcf-vxj5) / CVE-2025-50182 | urllib3 does not control redirects in browsers and Node.js | 2025-06-18 | `2.5.0` |
| `urllib3` | pip | medium | [GHSA-pq67-6m6q-mj2v](https://github.com/advisories/GHSA-pq67-6m6q-mj2v) / CVE-2025-50181 | urllib3 redirects are not disabled when retries are disabled on PoolManager instantiation | 2025-06-18 | `2.5.0` |
| `requests` | pip | medium | [GHSA-9hjg-9r4m-mvj7](https://github.com/advisories/GHSA-9hjg-9r4m-mvj7) / CVE-2024-47081 | Requests vulnerable to .netrc credentials leak via malicious URLs | 2025-06-09 | `2.32.4` |
| `jinja2` | pip | medium | [GHSA-cpwx-vrp4-4pq7](https://github.com/advisories/GHSA-cpwx-vrp4-4pq7) / CVE-2025-27516 | Jinja2 vulnerable to sandbox breakout through attr filter selecting format method | 2025-03-05 | `3.1.6` |
| `jinja2` | pip | medium | [GHSA-q2x7-8rv6-6q7h](https://github.com/advisories/GHSA-q2x7-8rv6-6q7h) / CVE-2024-56326 | Jinja has a sandbox breakout through indirect reference to format method | 2024-12-23 | `3.1.5` |
| `jinja2` | pip | medium | [GHSA-gmj6-6f8f-6699](https://github.com/advisories/GHSA-gmj6-6f8f-6699) / CVE-2024-56201 | Jinja has a sandbox breakout through malicious filenames | 2024-12-23 | `3.1.5` |
| `express` | npm | medium | [GHSA-cm5g-3pgc-8rg4](https://github.com/advisories/GHSA-cm5g-3pgc-8rg4) / CVE-2024-10491 | Express ressource injection | 2024-10-29 | `4.0.0-rc1` |
| `urllib3` | pip | medium | [GHSA-34jh-p97f-mpxf](https://github.com/advisories/GHSA-34jh-p97f-mpxf) / CVE-2024-37891 | urllib3's Proxy-Authorization request header isn't stripped during cross-origin redirects | 2024-06-17 | `1.26.19` |
| `requests` | pip | medium | [GHSA-9wx4-h78v-vm56](https://github.com/advisories/GHSA-9wx4-h78v-vm56) / CVE-2024-35195 | Requests `Session` object does not verify requests after making first request with verify=False | 2024-05-20 | `2.32.0` |
| `jinja2` | pip | medium | [GHSA-h75v-3vvj-5mfj](https://github.com/advisories/GHSA-h75v-3vvj-5mfj) / CVE-2024-34064 | Jinja vulnerable to HTML attribute injection when passing user input as keys to xmlattr filter | 2024-05-06 | `3.1.4` |
| `express` | npm | medium | [GHSA-rv95-896h-c2vc](https://github.com/advisories/GHSA-rv95-896h-c2vc) / CVE-2024-29041 | Express.js Open Redirect in malformed URLs | 2024-03-25 | `4.19.2` |
| `jinja2` | pip | medium | [GHSA-h5c8-rqwp-cp95](https://github.com/advisories/GHSA-h5c8-rqwp-cp95) / CVE-2024-22195 | Jinja vulnerable to HTML attribute injection when passing user input as keys to xmlattr filter | 2024-01-11 | `3.1.3` |
| `urllib3` | pip | medium | [GHSA-g4mx-q9vg-27p4](https://github.com/advisories/GHSA-g4mx-q9vg-27p4) / CVE-2023-45803 | urllib3's request body not stripped after redirect from 303 status changes request method to GET | 2023-10-17 | `2.0.7` |
| `urllib3` | pip | medium | [GHSA-gwvm-45gx-3cf8](https://github.com/advisories/GHSA-gwvm-45gx-3cf8) / CVE-2018-25091 | Authorization Header forwarded on redirect | 2023-10-15 | `1.24.2` |
| `requests` | pip | medium | [GHSA-j8r2-6x86-q33q](https://github.com/advisories/GHSA-j8r2-6x86-q33q) / CVE-2023-32681 | Unintended leak of Proxy-Authorization header in requests | 2023-05-22 | `2.31.0` |
| `jinja2` | pip | medium | [GHSA-fqh9-2qgg-h84h](https://github.com/advisories/GHSA-fqh9-2qgg-h84h) / CVE-2014-0012 | Insecure Temporary File in Jinja2 | 2022-05-17 | `2.7.2` |
| `requests` | pip | medium | [GHSA-cfj3-7x9c-4p3h](https://github.com/advisories/GHSA-cfj3-7x9c-4p3h) / CVE-2014-1829 | Exposure of Sensitive Information to an Unauthorized Actor in Requests | 2022-05-17 | `2.3.0` |
| `urllib3` | pip | medium | [GHSA-v4w5-p2hg-8fh6](https://github.com/advisories/GHSA-v4w5-p2hg-8fh6) / CVE-2016-9015 | Urllib3 Incorrect Certificate Validation | 2022-05-17 | `1.18.1` |
| `requests` | pip | medium | [GHSA-652x-xj99-gmcc](https://github.com/advisories/GHSA-652x-xj99-gmcc) / CVE-2014-1830 | Exposure of Sensitive Information to an Unauthorized Actor in Requests | 2022-05-14 | `2.3.0` |
| `requests` | pip | medium | [GHSA-pg2w-x9wp-vw92](https://github.com/advisories/GHSA-pg2w-x9wp-vw92) / CVE-2015-2296 | Python Requests Session Fixation | 2022-05-13 | `2.6.0` |
| `urllib3` | pip | medium | [GHSA-r64q-w8jr-g9qp](https://github.com/advisories/GHSA-r64q-w8jr-g9qp) / CVE-2019-11236 | Improper Neutralization of CRLF Sequences in urllib3 library for Python | 2022-05-13 | `1.24.3` |
| `lodash` | npm | medium | [GHSA-29mw-wpgm-hmr9](https://github.com/advisories/GHSA-29mw-wpgm-hmr9) / CVE-2020-28500 | Regular Expression Denial of Service (ReDoS) in lodash | 2022-01-06 | `4.17.21` |
| `urllib3` | pip | medium | [GHSA-wqvq-5m8c-6g24](https://github.com/advisories/GHSA-wqvq-5m8c-6g24) / CVE-2020-26137 | CRLF injection in urllib3 | 2021-06-18 | `1.25.9` |
| `jinja2` | pip | medium | [GHSA-g3rq-g295-4j3m](https://github.com/advisories/GHSA-g3rq-g295-4j3m) / CVE-2020-28493 | Regular Expression Denial of Service (ReDoS) in Jinja2 | 2021-03-19 | `2.11.3` |
| `urllib3` | pip | medium | [GHSA-5phf-pp7p-vc2r](https://github.com/advisories/GHSA-5phf-pp7p-vc2r) / CVE-2021-28363 | Using default SSLContext for HTTPS requests in an HTTPS proxy doesn't verify certificate hostname for proxy c… | 2021-03-19 | `1.26.4` |
| `lodash` | npm | medium | [GHSA-x5rq-j2xg-h7qm](https://github.com/advisories/GHSA-x5rq-j2xg-h7qm) / CVE-2019-1010266 | Regular Expression Denial of Service (ReDoS) in lodash | 2019-07-19 | `4.17.11` |
| `express` | npm | medium | [GHSA-gpvr-g6gh-9mc2](https://github.com/advisories/GHSA-gpvr-g6gh-9mc2) / CVE-2014-6393 | No Charset in Content-Type Header in express | 2018-10-23 | `3.11.0` |
| `lodash` | npm | medium | [GHSA-fvqr-27wr-82fm](https://github.com/advisories/GHSA-fvqr-27wr-82fm) / CVE-2018-3721 | Prototype Pollution in lodash | 2018-07-26 | `4.17.5` |
| `express` | npm | low | [GHSA-pj86-cfqh-vqx6](https://github.com/advisories/GHSA-pj86-cfqh-vqx6) / CVE-2024-51999 | Withdrawn Advisory: express improperly controls modification of query properties | 2025-12-01 | `4.22.0` |
| `express` | npm | low | [GHSA-jj78-5fmv-mv28](https://github.com/advisories/GHSA-jj78-5fmv-mv28) / CVE-2024-9266 | Express Open Redirect vulnerability | 2024-10-03 | `4.0.0-rc1` |
| `express` | npm | low | [GHSA-qw6h-vgh9-j6wx](https://github.com/advisories/GHSA-qw6h-vgh9-j6wx) / CVE-2024-43796 | express vulnerable to XSS via response.redirect() | 2024-09-10 | `4.20.0` |
| `lodash` | npm | low | [GHSA-8p5q-j9m2-g8wr](https://github.com/advisories/GHSA-8p5q-j9m2-g8wr) / CVE-2021-41720 | Withdrawn: Arbitrary code execution in lodash | 2021-12-03 | none published yet |

## Repository health

| Repo | Stars | Open issues | Archived | Last push | Latest release | Flags |
|---|---|---|---|---|---|---|
| [psf/requests](https://github.com/psf/requests) | 54927 | 266 | no | 2026-12-07 | [v2.34.2](https://github.com/psf/requests/releases/tag/v2.34.2) 2026-05-14 | ok |
| [lodash/lodash](https://github.com/lodash/lodash) | 61382 | 141 | no | 2026-10-01 | [4.18.1](https://github.com/lodash/lodash/releases/tag/4.18.1) 2026-04-01 | ok |
| [getnib/depradar](https://github.com/getnib/depradar) | 0 | 0 | no | 2026-12-22 | [v1.0.0](https://github.com/getnib/depradar/releases/tag/v1.0.0) 2026-12-20 | ok |

## GitHub Actions workflow refs

Scanned 3 workflow/action files: 3 remote `uses:` refs across 2 actions — **3 not pinned to a full commit SHA**, **3 behind the latest major release**.

| Workflow file:line | Action | Ref | Pinned | Resolved tag | Latest release | Majors behind | Note |
|---|---|---|---|---|---|---|---|
| `.github/workflows/depradar.yml:29` | `actions/checkout` | `v4` | **no** | — | v7.0.1 | 3 | mutable tag — pin to a commit SHA |
| `.github/workflows/depradar.yml:44` | `actions/upload-artifact` | `v4` | **no** | — | v7.0.2 | 3 | mutable tag — pin to a commit SHA |
| `.github/workflows/reservation-intake.yml:30` | `actions/checkout` | `v4` | **no** | — | v7.0.1 | 3 | mutable tag — pin to a commit SHA |

**Per action:** `actions/checkout` ×2 (2 unpinned) — 3 major(s) behind, `actions/upload-artifact` ×1 (1 unpinned) — 3 major(s) behind


## Packages checked

`pip:requests`, `pip:urllib3`, `pip:jinja2`, `npm:lodash`, `npm:express`, `npm:axios`

---
*Generated by [DepRadar](https://github.com/getnib/depradar) — free GitHub Action, weekly dependency risk digest — from public GitHub data. Informational only; always verify advisories before acting. Raw data: `feed.json`.*

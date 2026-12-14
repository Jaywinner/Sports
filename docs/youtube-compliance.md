# UK NOW SPORT: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guideThis guide covers the rules that matter for an AI-assisted UK news channel: YouTube
 UK NOW: YouTube channel and monetisation guidecompliance, monetisation, copyright and UK audience targeting. It is not legal advice.
 UK NOW: YouTube channel and monetisation guideYouTube's policies change; check the official pages linked at the end before you rely on a
 UK NOW: YouTube channel and monetisation guidedetail.
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guide## The three goals are separate
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guide1. **YouTube compliance.** AI-generated news is allowed, but it must be disclosed where
 UK NOW: YouTube channel and monetisation guide   required and must not mislead, impersonate or infringe.
 UK NOW: YouTube channel and monetisation guide2. **Monetisation.** YouTube evaluates whether the channel offers original, authentic
 UK NOW: YouTube channel and monetisation guide   value. A high-volume template that rewrites articles is not enough.
 UK NOW: YouTube channel and monetisation guide3. **UK audience.** You can make the channel strongly UK-focused. You cannot make a
 UK NOW: YouTube channel and monetisation guide   normal YouTube channel viewable only in the UK.
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guide## Key corrections
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guide- **AI content is allowed.** YouTube does not ban AI-generated videos from monetisation.
 UK NOW: YouTube channel and monetisation guide  The problem is misleading, mass-produced or repetitive content. Disclose realistic
 UK NOW: YouTube channel and monetisation guide  synthetic media.
 UK NOW: YouTube channel and monetisation guide- **Disclosure does not automatically demonetise you.** Use YouTube's altered or
 UK NOW: YouTube channel and monetisation guide  synthetic content disclosure when the video contains realistic AI-generated scenes or a
 UK NOW: YouTube channel and monetisation guide  realistic synthetic presenter. The channel and video descriptions should also say that
 UK NOW: YouTube channel and monetisation guide  AI assists production.
 UK NOW: YouTube channel and monetisation guide- **You cannot geo-lock a normal channel.** Setting the channel country to the UK does not
 UK NOW: YouTube channel and monetisation guide  restrict viewers. Territory blocking is a rights-management feature for certain
 UK NOW: YouTube channel and monetisation guide  partners using Content Manager, not an ordinary creator setting. Target UK viewers
 UK NOW: YouTube channel and monetisation guide  through content and language, then measure the UK share.
 UK NOW: YouTube channel and monetisation guide- **Set your country of residence truthfully.** If you operate from Nigeria, select
 UK NOW: YouTube channel and monetisation guide  Nigeria. Do not claim UK residence to look British. The content can still be entirely
 UK NOW: YouTube channel and monetisation guide  UK-focused. Check the current YouTube Partner Programme availability list for your
 UK NOW: YouTube channel and monetisation guide  country.
 UK NOW: YouTube channel and monetisation guide- **The API no longer stores a recording location.** YouTube deprecated
 UK NOW: YouTube channel and monetisation guide  `recordingDetails.locationDescription` and `recordingDetails.location`; both are cleared
 UK NOW: YouTube channel and monetisation guide  on insert and update. The workflow writes `Location: United Kingdom` in the description
 UK NOW: YouTube channel and monetisation guide  and sets `recordingDetails.recordingDate`. Set the Studio location field manually if you
 UK NOW: YouTube channel and monetisation guide  need it; do not claim a location that is not true.
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guide## What the pipeline now does
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guide- RSS images are **off by default**. The videos use the UK NOW logo, the logo palette
 UK NOW: YouTube channel and monetisation guide  (navy, red, blue and white) and original animated category visuals: gradients, rings,
 UK NOW: YouTube channel and monetisation guide  typography and a category badge. Set `USE_RSS_IMAGES=true` only when you have the
 UK NOW: YouTube channel and monetisation guide  rights to the publisher images.
 UK NOW: YouTube channel and monetisation guide- The landscape is an 8-10 minute, 8-story bulletin with key points and a
 UK NOW: YouTube channel and monetisation guide  why-it-matters line. The vertical is the short. Both keep the `AI-ASSISTED` label.
 UK NOW: YouTube channel and monetisation guide- The public `frontend/data/stories.json` contains only the headline, source, URL, date and
 UK NOW: YouTube channel and monetisation guide  category. Publisher summaries and images are not republished on the dashboard.
 UK NOW: YouTube channel and monetisation guide- The fallback script uses the headline and a neutral line, not the RSS summary. The
 UK NOW: YouTube channel and monetisation guide  Gemini prompt asks for original British English copy, source attribution, uncertainty
 UK NOW: YouTube channel and monetisation guide  labels and no invented quotes.
 UK NOW: YouTube channel and monetisation guide- The video shows an `AI-ASSISTED` label. The YouTube upload sets
 UK NOW: YouTube channel and monetisation guide  `status.containsSyntheticMedia`, `defaultLanguage` and `defaultAudioLanguage` to
 UK NOW: YouTube channel and monetisation guide  `en-GB`, and the description carries the AI disclosure and sources.
 UK NOW: YouTube channel and monetisation guide- YouTube uploads default to **public** through the growth brief, with **two long-form
 UK NOW: YouTube channel and monetisation guide  editions** (06:00 and 18:00 UTC) and **three Shorts** (06:00, 12:00 and 18:00 UTC).
 UK NOW: YouTube channel and monetisation guide  Set `YOUTUBE_PRIVACY_STATUS=private` when you need a human publishing gate.
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guide## Channel setup
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guideCreate a dedicated Google account, enable two-step verification, then create the channel.
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guide- **Name:** UK NOW
 UK NOW: YouTube channel and monetisation guide- **Handle:** choose an available UK NOW handle, for example `@UKNOWNews`.
 UK NOW: YouTube channel and monetisation guide- **Category:** News & Politics.
 UK NOW: YouTube channel and monetisation guide- **Language:** English (United Kingdom).
 UK NOW: YouTube channel and monetisation guide- **Country of residence:** your actual country. This is not an audience restriction.
 UK NOW: YouTube channel and monetisation guide- **Audience:** not made for kids, unless you deliberately target children.
 UK NOW: YouTube channel and monetisation guide- **Logo and banner:** original artwork. Do not use BBC, Sky or newspaper branding.
 UK NOW: YouTube channel and monetisation guide- **Links:** your site, contact and editorial policy.
 UK NOW: YouTube channel and monetisation guide- **Playlists:** the pipeline creates one playlist per UTC day, for example
 UK NOW: YouTube channel and monetisation guide  `UK NOW Daily | 9 December 2026`, and adds both the landscape bulletin and the
 UK NOW: YouTube channel and monetisation guide  Short. You can also add category playlists for Politics, Economy, Local News,
 UK NOW: YouTube channel and monetisation guide  Health & Public Services, Weather & Emergencies, and Technology & Business.
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guideSuggested channel description:
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guide> UK NOW | Britain, Informed.
 UK NOW: YouTube channel and monetisation guide>
 UK NOW: YouTube channel and monetisation guide> UK NOW brings you the latest developments in British politics, business, the economy,
 UK NOW: YouTube channel and monetisation guide> technology, public services, weather and communities, with clear explanations of what
 UK NOW: YouTube channel and monetisation guide> happened and why it matters.
 UK NOW: YouTube channel and monetisation guide>
 UK NOW: YouTube channel and monetisation guide> UK NOW uses artificial intelligence to assist with research, scriptwriting, narration
 UK NOW: YouTube channel and monetisation guide> and video production. Our news content is subject to human editorial review, source
 UK NOW: YouTube channel and monetisation guide> verification and accuracy checks before publication. Our presenters are fictional
 UK NOW: YouTube channel and monetisation guide> AI-generated characters and do not represent real journalists or public figures.
 UK NOW: YouTube channel and monetisation guide>
 UK NOW: YouTube channel and monetisation guide> We distinguish verified information, developing reports, allegations and commentary.
 UK NOW: YouTube channel and monetisation guide> Subscribe to UK NOW. Britain, informed.
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guideKeep the AI sentence in the channel description. Do not describe the channel as fully
 UK NOW: YouTube channel and monetisation guidehuman-written or human-presented.
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guide## Content strategy
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guideDo not make the channel only politics. Use six categories:
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guide1. UK Politics & Government.
 UK NOW: YouTube channel and monetisation guide2. UK Economy & Money.
 UK NOW: YouTube channel and monetisation guide3. UK Local News.
 UK NOW: YouTube channel and monetisation guide4. Health & Public Services.
 UK NOW: YouTube channel and monetisation guide5. Weather & Emergencies.
 UK NOW: YouTube channel and monetisation guide6. Technology & Business.
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guideEach video should contain:
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guide- A consistent UK NOW identity and original presentation.
 UK NOW: YouTube channel and monetisation guide- Independent research from more than one credible source for important claims.
 UK NOW: YouTube channel and monetisation guide- Original explanation: what happened, why it matters and who is affected.
 UK NOW: YouTube channel and monetisation guide- Original visuals: maps, charts, timelines, explainers or licensed footage.
 UK NOW: YouTube channel and monetisation guide- Human quality control: accuracy, context, sources, thumbnail and description.
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guideThe vertical is the **Shorts and traffic format**. The landscape is the long-form
 UK NOW: YouTube channel and monetisation guide8-10 minute bulletin with 8 stories, key points and a why-it-matters line. That is the
 UK NOW: YouTube channel and monetisation guideformat that can build watch time. The default schedule is two long-form editions and
 UK NOW: YouTube channel and monetisation guidethree Shorts per day. Each Short must use a different story and the same human review as
 UK NOW: YouTube channel and monetisation guidethe long-form. If the channel is new, reduce to one long-form and one Short until there
 UK NOW: YouTube channel and monetisation guideis an audience.
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guideAvoid:
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guide- Reading BBC, Sky or Guardian articles word for word.
 UK NOW: YouTube channel and monetisation guide- Uploading dozens of nearly identical AI videos from the same template.
 UK NOW: YouTube channel and monetisation guide- Making up quotes, statistics or eyewitness accounts.
 UK NOW: YouTube channel and monetisation guide- Using AI-generated footage to make an event look real when it did not happen.
 UK NOW: YouTube channel and monetisation guide- Sensational headlines that misrepresent the story.
 UK NOW: YouTube channel and monetisation guide- Treating a licence to use a clip as permission to make a minimally changed compilation.
 UK NOW: YouTube channel and monetisation guide  Copyright compliance and reused-content monetisation are separate tests.
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guide## AI disclosure
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guideIn YouTube Studio, during upload:
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guide1. Open the video details.
 UK NOW: YouTube channel and monetisation guide2. Find the altered or synthetic content question.
 UK NOW: YouTube channel and monetisation guide3. Select **Yes** when the video contains realistic AI-generated scenes, a realistic
 UK NOW: YouTube channel and monetisation guide   synthetic presenter, or realistic altered footage.
 UK NOW: YouTube channel and monetisation guide4. Complete the upload.
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guideThe API equivalent is `status.containsSyntheticMedia` on `videos.insert`. The pipeline sets
 UK NOW: YouTube channel and monetisation guideit by default. Do not turn it off for realistic synthetic content.
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guideAlso:
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guide- Keep the on-screen `AI-ASSISTED` label.
 UK NOW: YouTube channel and monetisation guide- Keep the AI sentence in the video description.
 UK NOW: YouTube channel and monetisation guide- Keep the AI sentence in the channel description.
 UK NOW: YouTube channel and monetisation guide- Do not use a real journalist's name, face or voice without consent.
 UK NOW: YouTube channel and monetisation guide- Do not imply a synthetic presenter is a real person.
 UK NOW: YouTube channel and monetisation guide- If you add realistic AI imagery of a real event, label it clearly. Better still, use
 UK NOW: YouTube channel and monetisation guide  explanatory graphics instead of realistic fabricated scenes.
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guide## Copyright
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guideFacts are not protected by copyright; the expression is. You can report the facts, but do
 UK NOW: YouTube channel and monetisation guidenot copy the article, photographs, video or audio.
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guide| Material | What to do |
 UK NOW: YouTube channel and monetisation guide| --- | --- |
 UK NOW: YouTube channel and monetisation guide| Government announcements | Summarise the facts and link to the original. |
 UK NOW: YouTube channel and monetisation guide| BBC, Sky and newspaper articles | Research the facts and write original copy. Do not republish the article. |
 UK NOW: YouTube channel and monetisation guide| Newspaper and agency photographs | Obtain a commercial licence, or use original graphics. |
 UK NOW: YouTube channel and monetisation guide| BBC and Sky video clips | Obtain a licence. Do not use without one. |
 UK NOW: YouTube channel and monetisation guide| Government photographs | Check the specific reuse licence. |
 UK NOW: YouTube channel and monetisation guide| Stock footage | Use commercially licensed material. |
 UK NOW: YouTube channel and monetisation guide| Music | Use the YouTube Audio Library or licensed music. |
 UK NOW: YouTube channel and monetisation guide| AI-generated illustrations | Use original prompts; label realistic fabricated scenes. |
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guideDo not rely on "fair use" as automatic protection. UK copyright law and US fair use are
 UK NOW: YouTube channel and monetisation guidenot the same, and the circumstances matter. Do not assume something is free because it is
 UK NOW: YouTube channel and monetisation guideonline.
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guideThe pipeline avoids RSS images by default and does not publish publisher summaries on the
 UK NOW: YouTube channel and monetisation guidedashboard. Keep it that way unless you have a licence.
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guide## News reporting standards
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guide- **Elections:** use verified electoral information. Do not fabricate voting claims.
 UK NOW: YouTube channel and monetisation guide- **Politics:** distinguish opinion, allegation and established fact.
 UK NOW: YouTube channel and monetisation guide- **Crime:** never describe an accused person as guilty before conviction.
 UK NOW: YouTube channel and monetisation guide- **Courts:** check the latest reporting and reporting restrictions.
 UK NOW: YouTube channel and monetisation guide- **Health:** prioritise NHS and other authoritative medical sources.
 UK NOW: YouTube channel and monetisation guide- **Emergencies:** verify with official emergency services.
 UK NOW: YouTube channel and monetisation guide- **Financial news:** attribute figures and separate forecasts from results.
 UK NOW: YouTube channel and monetisation guide- **Deaths and disasters:** verify reports and avoid sensational imagery.
 UK NOW: YouTube channel and monetisation guide- **Developing stories:** say clearly when information is unconfirmed.
 UK NOW: YouTube channel and monetisation guide- **Quotes:** never have the AI presenter invent a quote from the Prime Minister, a
 UK NOW: YouTube channel and monetisation guide  minister, a police officer or anyone else.
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guide## Monetisation
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guideYouTube Partner Programme thresholds, as published at the time of writing:
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guide**Early access**
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guide- 500 subscribers.
 UK NOW: YouTube channel and monetisation guide- Three public uploads in the last 90 days.
 UK NOW: YouTube channel and monetisation guide- 3,000 valid public watch hours in 12 months, or 3 million valid public Shorts views in
 UK NOW: YouTube channel and monetisation guide  90 days.
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guideEarly access unlocks eligible fan funding and shopping features, not automatic
 UK NOW: YouTube channel and monetisation guideadvertising revenue.
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guide**Full advertising revenue**
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guide- 1,000 subscribers.
 UK NOW: YouTube channel and monetisation guide- 4,000 valid public watch hours in 12 months, or 10 million valid public Shorts views in
 UK NOW: YouTube channel and monetisation guide  90 days.
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guideFull access unlocks eligibility for Watch Page ads, Shorts Feed ads and YouTube Premium
 UK NOW: YouTube channel and monetisation guiderevenue, subject to the remaining requirements and review.
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guideFor UK NOW, prioritise the long-form route:
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guide- A genuinely useful 8-12 minute news programme builds watch time.
 UK NOW: YouTube channel and monetisation guide- Shorts can introduce new viewers, but Shorts Feed watch time does not count toward the
 UK NOW: YouTube channel and monetisation guide  4,000 long-form hours.
 UK NOW: YouTube channel and monetisation guide- Do not chase 10 million Shorts views while neglecting the main broadcasts.
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guideYouTube's inauthentic-content policy targets mass-produced and repetitive material. A
 UK NOW: YouTube channel and monetisation guidechannel that uploads the same template many times a day is a monetisation risk even when
 UK NOW: YouTube channel and monetisation guideeach video is technically allowed. Five uploads a day is the ceiling for this MVP: keep
 UK NOW: YouTube channel and monetisation guidethe stories varied, add original analysis, and keep human review in the loop. Do not
 UK NOW: YouTube channel and monetisation guideraise `YOUTUBE_SHORTS_UPLOAD_HOURS` without a quota increase and a review of the
 UK NOW: YouTube channel and monetisation guideinauthentic-content risk.
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guideThe daily growth agent reports both full-YPP paths and the smaller gap. It compares the
 UK NOW: YouTube channel and monetisation guidelast 14 days with the previous 14 days, scores recent topics, formats and title patterns,
 UK NOW: YouTube channel and monetisation guideand attaches first-seven-day analytics to recent videos where the API returns them. It
 UK NOW: YouTube channel and monetisation guidewill not change strategy on a low sample: recent-topic, format and title advice needs at
 UK NOW: YouTube channel and monetisation guideleast 5 recent videos, 100 average views and first-seven-day analytics for both windows;
 UK NOW: YouTube channel and monetisation guidebelow that it keeps the UK-news-first default and tests one variable at a time. It
 UK NOW: YouTube channel and monetisation guidecovers a broad UK news mix and treats sport as one category. Sport can lead when it is
 UK NOW: YouTube channel and monetisation guidegenuinely the biggest story, and current football, cricket, rugby, F1, boxing and darts
 UK NOW: YouTube channel and monetisation guidestories can produce strong hooks, but every sport story must still be current,
 UK NOW: YouTube channel and monetisation guideconsequential and sourced. Do not force a sport angle onto unrelated news, do not let
 UK NOW: YouTube channel and monetisation guidesport take over the bulletin, and do not use a misleading thumbnail or title to chase the
 UK NOW: YouTube channel and monetisation guideShorts-view path.
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guide## UK audience targeting
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guideYou cannot guarantee that only UK viewers see the channel. You can make it overwhelmingly
 UK NOW: YouTube channel and monetisation guiderelevant to British viewers:
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guide- British English spelling, grammar and pronunciation.
 UK NOW: YouTube channel and monetisation guide- UK politics, economy, public services, weather, business and local developments.
 UK NOW: YouTube channel and monetisation guide- UK locations: London, Manchester, Birmingham, Leeds, Liverpool, Glasgow, Cardiff,
 UK NOW: YouTube channel and monetisation guide  Belfast.
 UK NOW: YouTube channel and monetisation guide- GBP and UK local time, including GMT and BST.
 UK NOW: YouTube channel and monetisation guide- Titles that use British terminology and relevant UK places.
 UK NOW: YouTube channel and monetisation guide- UK-specific hashtags used honestly. Do not add `#UK` to unrelated videos.
 UK NOW: YouTube channel and monetisation guide- Publishing times around UK viewing habits; test 07:00 and 18:00 UK time, plus evening
 UK NOW: YouTube channel and monetisation guide  Shorts and a weekend roundup.
 UK NOW: YouTube channel and monetisation guide- Community discussion about issues affecting people in Britain.
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guideMeasure the share of views and watch time from the United Kingdom in YouTube Analytics,
 UK NOW: YouTube channel and monetisation guidenot just total views. Adjust the schedule after about 30 days of data.
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guide## Publishing workflow
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guide1. Collect stories from approved feeds and official sources.
 UK NOW: YouTube channel and monetisation guide2. Corroborate important claims; record dates and primary evidence.
 UK NOW: YouTube channel and monetisation guide3. Generate an original script with AI assistance.
 UK NOW: YouTube channel and monetisation guide4. Check names, dates, numbers, quotes, allegations and uncertainty.
 UK NOW: YouTube channel and monetisation guide5. Render the video with original visuals and the AI label.
 UK NOW: YouTube channel and monetisation guide6. Upload to YouTube as **public** under the growth brief's `upload_policy`.
 UK NOW: YouTube channel and monetisation guide7. Review the public video, sources, thumbnail and description after upload.
 UK NOW: YouTube channel and monetisation guide8. Use `YOUTUBE_PRIVACY_STATUS=private` when you need a human gate before publishing.
 UK NOW: YouTube channel and monetisation guide9. Keep the dashboard approval record for your own audit trail.
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guideAutomatic public publishing removes the pre-publish human gate. Keep the
 UK NOW: YouTube channel and monetisation guideeditorial checks, source links and synthetic-media disclosure in place, and
 UK NOW: YouTube channel and monetisation guideswitch to `YOUTUBE_PRIVACY_STATUS=private` if the review process is not reliable.
 UK NOW: YouTube channel and monetisation guideYouTube's reused-content and inauthentic-content rules still apply.
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guide## Video metadata, chapters and daily playlists
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guideThe upload script now prepares the YouTube listing before it calls the API:
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guide- **Title:** a Gemini-written `youtube_title` that front-loads the UK keyword
 UK NOW: YouTube channel and monetisation guide  and curiosity gap, then `| UK NOW | <date>, <time> UTC` for the landscape and
 UK NOW: YouTube channel and monetisation guide  the same date/time plus `#Shorts` for the vertical. A manual `YOUTUBE_TITLE`
 UK NOW: YouTube channel and monetisation guide  override still wins.
 UK NOW: YouTube channel and monetisation guide- **Hook:** the script writes a 3-second spoken hook and a shorter Short hook;
 UK NOW: YouTube channel and monetisation guide  the pipeline prepends the hook to the narration and the Remotion intro shows
 UK NOW: YouTube channel and monetisation guide  the same line on screen.
 UK NOW: YouTube channel and monetisation guide- **Thumbnail:** a custom `1280x720` landscape and `1080x1920` vertical image
 UK NOW: YouTube channel and monetisation guide  with a 2-5 word caption, high-contrast category chip, red diagonal, UK NOW
 UK NOW: YouTube channel and monetisation guide  brand and date. Uploaded with `thumbnails.set`; the vertical falls back to
 UK NOW: YouTube channel and monetisation guide  the landscape image if YouTube rejects the vertical file.
 UK NOW: YouTube channel and monetisation guide- **Description:** the hook, intro, dated line, `Location: United Kingdom`,
 UK NOW: YouTube channel and monetisation guide  growth-promotion line, tap-to-jump chapters, the story list with
 UK NOW: YouTube channel and monetisation guide  why-it-matters notes, source URLs, subscribe CTA, rankable search-term line,
 UK NOW: YouTube channel and monetisation guide  editorial caveats, the AI disclosure and five hashtags.
 UK NOW: YouTube channel and monetisation guide- **Chapters:** built from the exact narration timings, so the timestamps match
 UK NOW: YouTube channel and monetisation guide  the rendered video. YouTube needs at least three chapters, a `00:00` first
 UK NOW: YouTube channel and monetisation guide  chapter and at least ten seconds per chapter; the script omits chapters when
 UK NOW: YouTube channel and monetisation guide  those conditions are not met. Shorts do not get long-video chapters.
 UK NOW: YouTube channel and monetisation guide- **Tags:** the growth brief's rankable search terms, UK news, British news, the
 UK NOW: YouTube channel and monetisation guide  source names, story categories, date, relevant headline keywords and current
 UK NOW: YouTube channel and monetisation guide  UK news trend terms from
 UK NOW: YouTube channel and monetisation guide  `videos.list?chart=mostPopular&regionCode=GB`, capped at YouTube's
 UK NOW: YouTube channel and monetisation guide  500-character limit.
 UK NOW: YouTube channel and monetisation guide- **Captions:** an English (UK) SRT track generated from the exact narration
 UK NOW: YouTube channel and monetisation guide  timings and uploaded with `captions.insert` when the token has the scope.
 UK NOW: YouTube channel and monetisation guide- **Engagement:** a first comment asks which story to follow next and carries
 UK NOW: YouTube channel and monetisation guide  the growth brief's subscribe CTA.
 UK NOW: YouTube channel and monetisation guide- **Playlists:** `UK NOW Daily | <date>`, the evergreen
 UK NOW: YouTube channel and monetisation guide  `UK NOW | UK News Explained` library, and `UK NOW Shorts`. The script reuses
 UK NOW: YouTube channel and monetisation guide  an existing playlist with the same title and skips duplicate video IDs, so a
 UK NOW: YouTube channel and monetisation guide  rerun does not add the same video twice.
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guideManual archive uploads use the same preparation. Each archive edition has a
 UK NOW: YouTube channel and monetisation guide`uk-now-metadata-<run_id>.json` sidecar with the original script, narration
 UK NOW: YouTube channel and monetisation guidetimings and custom thumbnail URLs. The dashboard passes its URL as
 UK NOW: YouTube channel and monetisation guide`YOUTUBE_METADATA_URL`; the upload script downloads it and derives the title,
 UK NOW: YouTube channel and monetisation guidedescription, chapters, tags, custom thumbnail and playlist date from the
 UK NOW: YouTube channel and monetisation guidearchived edition. Archive entries created before sidecars still upload with the
 UK NOW: YouTube channel and monetisation guideedition title and standard description/tags, but they cannot have accurate
 UK NOW: YouTube channel and monetisation guidechapters or custom thumbnails without the original assets.
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guideChapters, playlists, thumbnails and captions need the full
 UK NOW: YouTube channel and monetisation guide`https://www.googleapis.com/auth/youtube` scope; captions and comments also
 UK NOW: YouTube channel and monetisation guideneed `https://www.googleapis.com/auth/youtube.force-ssl`. The upload-only scope
 UK NOW: YouTube channel and monetisation guidecan upload videos but cannot manage playlists, captions or comments. If a step
 UK NOW: YouTube channel and monetisation guidelogs a permission warning, re-run `scripts/youtube_auth.py` with
 UK NOW: YouTube channel and monetisation guide`YOUTUBE_OAUTH_SCOPE=https://www.googleapis.com/auth/youtube.force-ssl`, set
 UK NOW: YouTube channel and monetisation guidethe same repository variable, and replace `YOUTUBE_REFRESH_TOKEN`. Set
 UK NOW: YouTube channel and monetisation guide`YOUTUBE_PLAYLIST_ENABLED=false` to disable daily playlists, and use
 UK NOW: YouTube channel and monetisation guide`YOUTUBE_PLAYLIST_PRIVACY` to choose `public`, `unlisted` or `private`.
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guide## Checklist
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guide- [ ] Channel country set truthfully.
 UK NOW: YouTube channel and monetisation guide- [ ] Language set to English (United Kingdom).
 UK NOW: YouTube channel and monetisation guide- [ ] AI disclosure in the channel description.
 UK NOW: YouTube channel and monetisation guide- [ ] AI disclosure in every video description.
 UK NOW: YouTube channel and monetisation guide- [ ] `containsSyntheticMedia` set for realistic synthetic content.
 UK NOW: YouTube channel and monetisation guide- [ ] On-screen `AI-ASSISTED` label.
 UK NOW: YouTube channel and monetisation guide- [ ] No RSS images unless licensed.
 UK NOW: YouTube channel and monetisation guide- [ ] No BBC, Sky or newspaper clips without a licence.
 UK NOW: YouTube channel and monetisation guide- [ ] No invented quotes or statistics.
 UK NOW: YouTube channel and monetisation guide- [ ] Sources listed in the description.
 UK NOW: YouTube channel and monetisation guide- [ ] Chapters start at 00:00 and match the video.
 UK NOW: YouTube channel and monetisation guide- [ ] Both formats are in the correct daily playlist.
 UK NOW: YouTube channel and monetisation guide- [ ] Human review before publishing.
 UK NOW: YouTube channel and monetisation guide- [ ] Two or three original long-form editions per day or week.
 UK NOW: YouTube channel and monetisation guide- [ ] Shorts used for traffic, not as the whole strategy.
 UK NOW: YouTube channel and monetisation guide- [ ] UK analytics reviewed monthly.
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guide## Official links
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guide- YouTube AI disclosure: https://support.google.com/youtube/answer/14328491
 UK NOW: YouTube channel and monetisation guide- Inauthentic content policy: https://support.google.com/youtube/answer/1311392
 UK NOW: YouTube channel and monetisation guide- YouTube Partner Programme: https://support.google.com/youtube/answer/72851
 UK NOW: YouTube channel and monetisation guide- Copyright basics: https://support.google.com/youtube/answer/2797466
 UK NOW: YouTube channel and monetisation guide- Community Guidelines: https://www.youtube.com/howyoutubeworks/policies/community-guidelines/
 UK NOW: YouTube channel and monetisation guide- Misinformation: https://support.google.com/youtube/answer/10834785
 UK NOW: YouTube channel and monetisation guide- Elections: https://support.google.com/youtube/answer/9777243
 UK NOW: YouTube channel and monetisation guide- Channel country settings: https://support.google.com/youtube/answer/8767248
 UK NOW: YouTube channel and monetisation guide- YouTube Data API quota: https://console.cloud.google.com/apis/api/youtube.googleapis.com/quotas
 UK NOW: YouTube channel and monetisation guide- YouTube API Services Terms: https://developers.google.com/youtube/terms/api-services-terms-of-service
 UK NOW: YouTube channel and monetisation guide
 UK NOW: YouTube channel and monetisation guideWhen a policy and this guide disagree, follow the current official YouTube policy.

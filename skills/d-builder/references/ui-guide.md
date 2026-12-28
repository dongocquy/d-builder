# UI/UX guide

Read before writing `ui`. Users judge a product mostly by its interface, so decide every region of every screen now, not while coding.

## 1. Context decides everything

Who uses it, standing or sitting, one hand or two, indoors or in sunlight, seconds a day or a whole shift, what a wrong tap costs. From that choose density, type size, target size, light or dark.

## 2. Shell, in `ui.layout`

Decide for each chosen device. Write what is in each region, or "unused".

| Region | Phone | Desktop |
|---|---|---|
| top | screen title, back, 1-2 secondary actions | logo, search, create, notifications, account |
| bottom | 3-5 tabs with the main action in the middle, or a fixed action button | usually unused |
| left | unused, or a drawer for rare items | navigation sidebar, collapsible |
| right | unused; details open as a bottom sheet | detail panel, filters, activity, only when side-by-side helps |
| overlay | bottom sheet, toast, confirmation | modal, drawer, toast |

Daily actions take one tap, within thumb reach on a phone. Desktop is designed on its own, not a stretched phone layout.

## 3. Page inventory, in `ui.inventory`

Decide yes or no, with a reason, for each. Nothing is yes by default.

- Entry: sign in, sign up, forgotten password, invitation, first-run onboarding.
- Core: dashboard or home, list, detail, create/edit, search, filters.
- People: profile, settings, notifications, members and permissions.
- System: help, admin, audit log, billing, 404, no permission, maintenance.

`profile` and `settings` must always be decided. A profile is needed when others see you or you have personal data to edit. Settings are needed when users want something other than the default.

A dashboard holds only numbers and tasks the viewer can act on, the most important one largest, on top, visible without scrolling.

## 4. Each screen, in `screens[].zones`

`top`, `body` (top to bottom), `bottom`, `left`, `right`, `actions` (what leads where), `states` (empty, loading, error, no permission, very long data). `top` and `body` are required.

## 5. Motion by industry, in `ui.motion`

Motion tells people what just happened. Record where, what and why. Keep it 150-300ms, animate `transform` and `opacity`, respect `prefers-reduced-motion`.

| Industry | Use | Avoid |
|---|---|---|
| Finance, accounting | clear save confirmation, smooth bars, undo | celebration, shaking, long counting numbers |
| Field operations, maps, IoT | continuous marker movement, restrained alert pulse, lost-connection state | decoration, long transitions |
| Social, community | light reaction pop, new posts sliding in, skeletons | autoplay, endless feeds in a work tool |
| Internal B2B admin | fast state changes, sliding drawers, kept scroll position | anything that slows people used all day |
| Education, health, children | progress, encouragement on completion | needless countdown pressure |
| Retail | add-to-cart feedback, smooth imagery | interrupting popups |

For other industries reason from section 1. Promised motion must be visible in the preview, as CSS in `ui.base_css`.

## 6. Check before asking for approval

Screenshot the main screen on each device and look: text contrast at least 4.5:1, targets at least 44px, nothing hidden behind the tab bar, no sideways overflow.

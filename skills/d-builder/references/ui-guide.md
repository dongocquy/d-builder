# UI/UX guide

Read before writing `ui`. Users judge a product mostly by its interface, so decide every region of every screen now, not while coding.

## 1. Context decides everything

Who uses it, standing or sitting, one hand or two, indoors or in sunlight, seconds a day or a whole shift, what a wrong tap costs. From that choose density, type size, target size, light or dark.

## 2. Design direction, before any HTML

A screen with every region and button in place can still be a coloured wireframe. That is what you get by going from the zone list straight to CSS. Decide the design first, in `ui.design`:

| Key | Answer |
|---|---|
| `user_moment` | Where the user is and the one thing they must not miss there |
| `signature` | One element borrowed from their world that does the main job: a red field sign, a boarding pass, a shelf label, a shift board. Spend the boldness here and keep the rest quiet |
| `palette` | 4-6 named hex values with their roles, taken from the subject's materials and conventions |
| `type` | A real typeface that covers the user's language (check diacritics), and a scale with clear steps |
| `rejected_default` | What you would have drawn for any app of this kind, and what you do instead |

Load a design skill if one is available (for example `frontend-design`); this is where it applies. Ask for reference apps only if the user offered none and you cannot infer their taste; do not wait for an answer.

`rejected_default` is a real check. "White cards, one green accent, system font, five text tabs, avatar initials" fits every app, so it says nothing about this one.

### Directions that differ

Give three directions for the main screen (`ui.design.main_screen`), recommended first. Each has its own `idea`, its own **markup** for that screen (`styles[].screens`), and its own type and hierarchy. Recolouring one layout is not a choice. Name what each is good for and what it gives up; the last part is what lets the user pick. Other screens are drawn once, in the recommended direction, and share its classes.

### The quality floor

- **Hierarchy:** squint at the screen; one thing should stand out, and it is the user's main job. Vary size, weight and surface by importance. A stack of identical cards or full-width buttons has none.
- **One primary action** per screen. The others are quieter, or are icons with labels.
- **Icons** in navigation and actions, one line style: `{{icon:home}}` in screen HTML (names in `plan-format.md`), or inline SVG. No emoji standing in for icons.
- **Imagery** where the subject is visual (places, products, photos people send). Draw a simple SVG placeholder and say it is one; grey boxes and lone initials read as unfinished.
- **Data shaped, not listed:** show a deadline as days on a strip, progress as a bar, status as a mark you can see across a room.
- **Spacing** on one scale (4, 8, 12, 16, 24, 32); related things closer than unrelated ones.
- **Desktop** is its own composition (sidebar, content, a panel of what needs attention), shown with `@media (min-width: 900px)`, not a wide phone.
- **Words** are the user's own; a button says what happens.

A feature the design needs but scope lacks (a field, photos on posts) goes to the user as a decision. Do not draw it and leave it out of the tasks.

## 3. Shell, in `ui.layout`

Decide for each chosen device. Write what is in each region, or "unused".

| Region | Phone | Desktop |
|---|---|---|
| top | screen title, back, 1-2 secondary actions | logo, search, create, notifications, account |
| bottom | 3-5 tabs with the main action in the middle, or a fixed action button | usually unused |
| left | unused, or a drawer for rare items | navigation sidebar, collapsible |
| right | unused; details open as a bottom sheet | detail panel, filters, activity, only when side-by-side helps |
| overlay | bottom sheet, toast, confirmation | modal, drawer, toast |

Daily actions take one tap, within thumb reach on a phone. Desktop is designed on its own, not a stretched phone layout.

## 4. Page inventory, in `ui.inventory`

Decide yes or no, with a reason, for each. Nothing is yes by default.

- Entry: sign in, sign up, forgotten password, invitation, first-run onboarding.
- Core: dashboard or home, list, detail, create/edit, search, filters.
- People: profile, settings, notifications, members and permissions.
- System: help, admin, audit log, billing, 404, no permission, maintenance.

`profile` and `settings` must always be decided. A profile is needed when others see you or you have personal data to edit. Settings are needed when users want something other than the default.

A dashboard holds only numbers and tasks the viewer can act on, the most important one largest, on top, visible without scrolling.

## 5. Each screen, in `screens[].zones`

`top`, `body` (top to bottom), `bottom`, `left`, `right`, `actions` (what leads where), `states` (empty, loading, error, no permission, very long data). `top` and `body` are required.

## 6. Motion by industry, in `ui.motion`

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

## 7. Look, criticise, redo

Code that passes validation says nothing about looks. Before asking for approval, screenshot the main screen in every direction, on every device, and open the images. Judge them as a picky client would:

1. Can you tell which product and industry this is with the name covered?
2. Does the eye land on the main job first?
3. Are the three directions different at thumbnail size?
4. Is anything a default nobody chose (system font, text-only tabs, identical boxes, empty lower half)?
5. Does desktop use its width?
6. Contrast 4.5:1, targets 44px, nothing hidden behind the tab bar, no sideways overflow.

A "no" means change it and screenshot again. Plan at least one redo; the first render is rarely the one to show.

## 8. While building

The approved preview is the minimum, not a sketch. Carry its tokens, typeface, icons and signature element into the product before writing screens, and compare screenshots side by side. Matching a weak preview proves nothing: if the built screen looks unfinished, fix it and record the change.

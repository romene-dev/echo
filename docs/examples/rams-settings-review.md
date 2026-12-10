# Before and after: a Dieter Rams echo reviews a settings screen

A real Echo run, condensed. The Dieter Rams echo is an AI simulation built from his public interviews, speeches and writing. It is not the man, and he has not seen this screen.

![Before and after: the settings screen, then the same screen with the echo's six fixes applied](../../assets/rams-settings-before-after.png)

## The screen we gave it

Mobile app, one long scrolling settings screen:

1. A promotional banner at the top: "Upgrade to Pro, 40% off!" with a countdown timer and confetti.
2. 14 toggles in one flat list, no grouping.
3. Each toggle row has an icon in a different colour, a title and a grey subtitle.
4. Three button styles at the bottom: a gradient "Save changes", an outlined "Reset to defaults" and a red "Delete account" link.
5. Two fonts: a rounded display font for headers and a system font for rows.
6. Changes only apply after tapping "Save changes"; leaving the screen discards them without warning.

## What the echo said

> My judgement: this is a settings screen dressed up as an advertisement. A settings screen is a tool. It should be quiet and it should be clear. Yours is neither.

In order of importance:

1. **The banner.** "This screams for attention in the one place a person comes to do a small, practical job." The countdown pushes a decision with pressure instead of value. Remove it; if Pro is worth having, one plain line at the bottom: "Pro: what it includes".
2. **Changes thrown away without warning.** "The product lies about its state. A switch that shows 'on' must be on." Apply each toggle the moment it is touched, and the Save button is no longer needed.
3. **Fourteen toggles in one flat list.** "There is no order here, only a heap. First take things away." Merge the four notification switches into one section, make dark mode one choice (Light, Dark, Automatic), then group: Notifications, Appearance, Sound and touch, Media and data, Privacy, Beta.
4. **Five icon colours.** "If the colour does not tell the user something, it is decoration." One neutral colour, or drop icons where the title is clear. Keep a subtitle only where it says something the title does not.
5. **Three button styles.** "Three languages for three buttons." Reset becomes a plain row; Delete account moves to its own Account section, still red, "because red here means danger", with a confirmation step.
6. **Two fonts.** "Use the system font throughout and let size and weight make the hierarchy."

> It will look plain. Good. Plain is what lets it still be right in five years.

The "after" screen applies those six fixes and nothing else.

## Try it

```text
/echo create Dieter Rams
Ask Dieter Rams to review this screen
```

Install: see the [README](../../README.md#install).

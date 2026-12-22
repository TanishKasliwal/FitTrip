# FitTrip demo guide

## Three ways to show the project

1. **One click.** Start the app and press **Try the demo** on the first screen. It creates a sample profile with six weeks of weigh-ins and a week of meals.
2. **From the command line.** Run `python -m app.demo`. It prints a line to paste into the browser console (F12) to switch to the demo profile.
3. **Your own profile.** Go through the three setup steps. Fine for a live demo, because the ring fills as you type.

## A two-minute walkthrough

| Time | What to do | What to say |
|---|---|---|
| 0:00 | Open the setup screen. Type a name, then age, height and weight. | "As you type, the ring previews your daily calories. That's a Mifflin-St Jeor estimate in the browser, and the server calculates the real numbers." |
| 0:25 | Press **Try the demo**. | "To save time I'll load sample data: six weeks of weigh-ins and a week of meals." |
| 0:35 | Point at the dashboard: ring, macro bars, BMI scale, chart. Hover the chart. | "The ring lights up as meals are logged. Macros show eaten against target, and the chart is hand-built SVG with no chart library." |
| 1:00 | Go to **Meals**, add a food with a quick-amount chip, step back a day. | "Each meal saves a snapshot of its nutrition, so history doesn't change if I fix the food table later." |
| 1:20 | Go to **Weight**, log a weigh-in. | "Weigh-ins feed the chart and the summary." |
| 1:35 | Back on **Today**, press **Play your story**. Tap through, ending on the finale. | "Story mode turns the data into a recap. It pulls the last seven days from the API." |
| 1:55 | Show `/docs`, then the test run. | "The API documents itself, and 57 tests cover the maths, database, services and endpoints." |

## Recording a clip for the README

On Windows:

- **GIF:** install ScreenToGif (free), record the browser window while following the table above, and save as `docs/demo.gif`. Keep it under about 10 MB and 15 seconds.
- **Video:** press `Win + G` to open Xbox Game Bar and record. Upload to YouTube as unlisted and link it from the README.

To show it in the README, add this under the screenshots:

```markdown
![Demo](docs/demo.gif)
```

Tips: use a browser window around 1440 x 900, hide bookmarks bars and extensions, and start from a fresh profile (press **Start over** on the Profile page).

## Refreshing the screenshots

Take them with `Win + Shift + S`, then save into `docs/screenshots/` with these names: `dashboard.png`, `setup.png`, `story.png`, `mobile.png`, `meals.png`, `weight.png`. For the phone shot, open DevTools (F12), toggle the device toolbar (Ctrl + Shift + M) and pick a phone size.

## Questions you might be asked

**Why separate calculations, services and routes?**
So the maths can be tested without a database or web server, and the API layer stays thin. Changing one layer doesn't ripple into the others.

**How did you test it?**
pytest with an in-memory SQLite database and FastAPI's test client. I checked the formulas by hand against known values, then wrote the tests with those numbers.

**Why SQLite?**
It needs no server, which suits a single-user project. SQLAlchemy would let me move to PostgreSQL by changing the connection string, though I'd add migrations first.

**What was the hardest part?**
Keeping the browser and server numbers consistent. The setup preview repeats the formula for instant feedback, so I verified it matches the server for the same inputs.

**What would you improve next?**
Accounts, because right now any caller who guesses a user id can read that profile. After that: editing and deleting meals, a larger food database, and a diet planner that respects a budget.

**What does the demo endpoint do?**
It creates a sample user with realistic weights and meals using the same service functions as the normal flow, so the demo exercises the real code paths.

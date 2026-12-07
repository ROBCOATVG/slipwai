# A hosted board and the machine's policy

**The rule.** A machine may carry one file that says what a board on it may offer and where a browser
reaches it. A missing file is no policy, and a missing key is no limit.

**The reason.** On a laptop the person who picks an agent, a model or a target answers for the choice. On a
machine an organisation hosts, the organisation has already made those choices, and a list that still shows
the rest is a list somebody picks from once.

**The command.** `python3 scripts/agents/machine.py`, in a project, prints the policy this machine has.

## The file

`/etc/slipwai/policy.json`, or `%ProgramData%\slipwai\policy.json` on Windows. It sits outside every home
directory so the account the board runs as cannot change it.

```json
{
  "harnesses": ["claude", "codex"],
  "models": {"claude": ["opus", "sonnet"]},
  "targets": ["none", "azure"],
  "installs": false,
  "sign_in": false,
  "origin": "https://board.example.org",
  "preview": "https://try-{port}.example.org"
}
```

| Key | What it does |
|---|---|
| `harnesses` | The harnesses this machine may use. Any other is not listed on the Settings page, is not picked by Auto, cannot be saved, and is refused by `adopt --integration`. `make check-agents` fails in a project initialised for one |
| `models` | For each harness, the model identifiers allowed. The Settings page lists only those. A session whose agent starts on another model is moved to the first one allowed. A fleet stage mapped to another model in `.specify/models.json` runs on the host model, and says so |
| `targets` | The deployment targets offered. Any other is left off every list, and `generate` and `adopt` refuse it by name |
| `installs` | `false` removes the Install button for agents from the Settings page |
| `sign_in` | `false` removes the agents' Sign in buttons from the Settings page |
| `origin` | The address a browser reaches the board at when a gateway stands in front of it. The board takes a POST from this origin and still refuses every other one |
| `preview` | What a port on this machine is called from a browser elsewhere, with `{port}` where the number goes. Try it gives the app's address in this form and starts the browser app listening on every address |

A value outside a list is not shown at all. It is not greyed out and no reason is printed beside it.

A file that cannot be read, or is not a JSON object, allows nothing. The Settings page says which file and
why.

## What the policy does not do

The policy is not a security boundary. It decides what slipwai offers. What an agent on the machine can
reach is decided by the account it runs as and by the network, and a harness has its own managed settings
for which provider it calls.

## Open as

Where `preview` is set, a browser cannot reach the sign-in server Try it runs beside the app, because that
server is on the board's machine. So the Try it card's links open the app already signed in:

1. The link goes to the board's `/try/as` route, naming a person and an address in the app.
2. The board runs `scripts/agents/try_it.py session <person>`, which signs in at the local server and
   prints the tokens.
3. The board redirects the browser to the app with the tokens in the address's fragment. A browser does
   not send a fragment to any server.
4. The app's sign-in module stores them, in a development build only.

The service checks those tokens as it checks any other. The board refuses an address that is not under the
app Try it is running. An app whose sign-in module cannot take a handed sign-in keeps the name and password
on the card.

The app's own Sign out button sends the browser to the sign-in server and so does not work on a hosted
board. Open the app as another person from the card instead.

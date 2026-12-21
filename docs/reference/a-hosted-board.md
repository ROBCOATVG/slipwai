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
  "target": "azure",
  "repository": "https://github.com/example/{name}",
  "installs": false,
  "sign_in": false,
  "origin": "https://board.example.org",
  "preview": "https://try-{port}.example.org",
  "projects": "~/projects",
  "person": {"header": "X-Slipwai-User", "from": "10.0.0.5"}
}
```

| Key | What it does |
|---|---|
| `harnesses` | The harnesses this machine may use. Any other is not listed on the Settings page, is not picked by Auto, cannot be saved, and is refused by `adopt --integration`. `make check-agents` fails in a project initialised for one |
| `models` | For each harness, the model identifiers allowed. The Settings page lists only those. A session whose agent starts on another model is moved to the first one allowed. A fleet stage mapped to another model in `.specify/models.json` runs on the host model, and says so |
| `targets` | The deployment targets offered. Any other is left off every list, and `generate` and `adopt` refuse it by name |
| `target` | The one of those picked before anybody picks, on the hand-over page, the form and the terminal. A brief that says where it runs is still taken at its word. Without it, that is this machine |
| `repository` | Where a project that deploys is pushed when nobody has said, with `{name}` for the project's name. It fills in the hand-over page's repository, and stands in for one left empty on the form |
| `installs` | `false` removes every Install button from the Settings page: the one beside an agent, and the ones for tools on the *This machine* card, which then says the machine's administrator installs what is missing. The board refuses either install if it is asked for anyway |
| `sign_in` | `false` removes the agents' Sign in buttons from the Settings page |
| `origin` | The address a browser reaches the board at when a gateway stands in front of it. The board takes a POST from this origin and still refuses every other one |
| `preview` | What a port on this machine is called from a browser elsewhere, with `{port}` where the number goes. Try it gives the app's address in this form and starts the browser app listening on every address, on a port a gateway forwards: see [Ports](#ports) |
| `projects` | The one folder the board keeps its projects in. With it, nobody at the board is asked for a path on the machine: see [Folders](#folders) |
| `person` | Who is at the board, where several people share it: the header a gateway names the signed-in person in, and the one address that gateway reaches the board from. See [People](#people) |

A value outside a list is not shown at all. It is not greyed out and no reason is printed beside it.

A file that cannot be read, or is not a JSON object, allows nothing. The Settings page says which file and
why.

## What the policy does not do

The policy is not a security boundary. It decides what slipwai offers. What an agent on the machine can
reach is decided by the account it runs as and by the network, and a harness has its own managed settings
for which provider it calls.

## People

A board on a person's own machine has one person at it, and says "you". A hosted board can be shared by a
team. The gateway in front of it signs each person in and names their login in a header on every request,
and the policy's `person` says which header and which address it comes from.

The board believes the header only from that address. A request from anywhere else, an agent on the same
machine included, names nobody, whatever its headers say. The gateway removes the header from what a browser
sends, so only its own word reaches the board.

With a person named:

- **What they say is theirs.** A message to a slice or a captain, a steer, an answer, a tell to every
  captain and the board's own log lines (Mark read, a need ticked, Go ahead) record the login beside what
  they already said, as `"person": "<login>"`.
- **Each reader is "you".** Threads, the captain's log and the Tell every captain strip say "you" for the
  person reading and `@<login>` for anybody else. A record that names nobody is "you", as before.
- **Their commits are theirs.** Whatever an action starts — a cast-off, a stage, an agent — is told whose
  action it was, in `SLIPWAI_PERSON` and `SLIPWAI_PERSON_EMAIL`, and the project's
  `.githooks/prepare-commit-msg` adds `Co-Authored-By: <login> <id+login@users.noreply.github.com>` to
  every commit it makes, `--no-verify` ones included. The address is looked up on GitHub once per login.

A run that several people steer has the person who started it as its co-author. What each of the others did
is in its threads and log. A repository whose `core.hooksPath` points somewhere else (husky, lefthook) does
not run the project's hooks, so its commits name nobody.

## Ports

Whoever puts a gateway in front of the machine has two things to let through, and nothing else.

| Port | What answers on it |
|---|---|
| The board's, 8099 unless `--port` says otherwise | The board, served for a gateway with `slipwai bridge --serve --host 0.0.0.0` |
| 3000 to 9999 | The apps Try it runs, each at the policy's `preview` name for its port |

Try it serves each app on the port `project.json` gives it plus 1000 (`TRY_IT_PORT_OFFSET` moves that), so
the TypeScript package's browser app on 5173 is at `https://try-6173.example.org` under the policy above.
Where `preview` is set, Try it refuses to start a browser app whose port would fall outside 3000 to 9999,
and names the app and how to move it. A project with no browser app is held to the same range for its first
service, which is what the card then links to. Without `preview` no port is refused.

The browser reaches only those. The service a browser app calls, the database and the sign-in server stay
on the machine: the app's dev server passes calls to the service on, and [Open as](#open-as) stands in for
the sign-in server.

## Folders

A board on a person's own machine asks that machine for a folder, with the dialog every other program
there opens. A hosted board has no such dialog, and a path on its machine means nothing to somebody at a
browser. Where the policy names `projects`, each folder question becomes what it is for that person:

| The question | On a hosted board |
|---|---|
| Where the project is made | Not asked. It is made in the projects folder |
| The folder a brief is in | **Choose a folder from your computer**. The browser uploads it |
| A requirements document on the adopt tab | **Choose a file from your computer**. The browser uploads it |
| The repository to adopt | Its address, `https://<host>/<owner>/<name>` or `git@<host>:<owner>/<name>`. **Fetch it** clones it into the projects folder |
| The project a window shows | A list of the projects in the projects folder, by name |

Each still gives the form a path on the board's machine, so nothing behind the form changes: a brief is
checked and copied into its project exactly as one chosen on a laptop is.

An upload is held to what a brief already is: at most 200 files and 50 MB. A dotfile, or anything under a
dot-directory, is not sent. Every file keeps its place in the folder. Uploads are put under `.uploads/` in
the projects folder and removed a day after they were last touched.

A repository already in the projects folder from the same address is used as it is. One of the same name
from another address is refused. The clone uses whatever access to the forge the board's account has.

Without `projects` none of this applies, whatever else the machine has: the board uses the machine's own
dialog, or a typed path where there is none.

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

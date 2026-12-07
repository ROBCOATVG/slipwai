"""A folder, asked for on a page: the button that opens this machine's dialog, and the field it fills in.

Two pages ask for a folder — the interview, for where the project is made and where the brief is, and the
adoption tab, for the repository — and a person should meet the same control on both. Before this the
interview had it and the adoption tab was a text box, which is what a person noticed first.
"""
from __future__ import annotations

from pathlib import Path

from .folder_choice import asking
from .hosted_folders import listed, uploaded
from .machine_policy import projects
from .page_shell import esc


def folder_field(name: str, value: str, required: bool = False, file: bool = False) -> str:
    """A button and the folder it chose, not a file input. A browser may not learn where anything is on the
    disk — that is the rule, not an oversight — so the board asks the machine for it with the same dialog
    every other program on this computer opens. Only where this machine has no such dialog is the path
    typed, and then the field is an ordinary one. A `file` is chosen the same way."""
    kind = "file" if file else "folder"
    if projects() is not None:
        return hosted_field(name, value, required, file)
    field = (f'<input id="{esc(name)}" name="{esc(name)}" value="{esc(value)}" '
             f'placeholder="a {kind} on this machine"{" required" if required else ""}')
    if not asking(Path.home()):
        return f'<div class="path">{field}></div>'
    return (f'<div class="path">{field} readonly data-choose="{esc(name)}">'
            f'<button type="button" class="install" data-choose="{esc(name)}">Choose {kind}…</button></div>')


def hosted_field(name: str, value: str, required: bool, file: bool) -> str:
    """The same question on a board whose machine nobody at it can see (`hosted_folders.py`): a folder or a
    file of the person's own is uploaded, a repository is cloned from its address, a project is picked by
    name, and where a project is made is not asked — it is the board's projects folder. Each still fills in
    the one field the form reads, with a path on this machine, so nothing behind the form changes."""
    need = " required" if required else ""
    if name == "output":
        return (f'<div class="hosted"><input type="hidden" id="output" name="output" value="{esc(str(projects()))}">'
                '<span class="empty">Kept with your projects on this board.</span></div>')
    if name == "attach":
        rows = "".join(f'<option value="{esc(path)}"{" selected" if path == value else ""}>{esc(named)}</option>'
                       for named, path in listed())
        return (f'<div class="path"><select id="attach" name="attach" data-project>'
                f'<option value="">Choose a project…</option>{rows}</select></div>')
    if name == "root":
        here = Path(value).name if value and projects() in Path(value).parents else ""
        said = f"Fetched: {here}" if here else "The address of the repository to adopt."
        return (f'<div class="hosted"><input type="hidden" id="root" name="root" value="{esc(value if here else "")}">'
                f'<div class="path"><input id="root-address" placeholder="https://github.com/owner/name"{need}>'
                '<button type="button" class="install" data-clone="root">Fetch it</button></div>'
                f'<span class="empty" data-said>{esc(said)}</span></div>')
    have = uploaded(value)
    what = "file" if file else "folder"
    return (f'<div class="hosted"><input type="hidden" id="{esc(name)}" name="{esc(name)}" value="{esc(value)}"{need}>'
            f'<input type="file" data-upload="{esc(name)}" hidden{" data-file" if file else " webkitdirectory"}>'
            f'<button type="button" class="install" data-pick="{esc(name)}">'
            f'{"Choose another" if have else "Choose a"} {what} from your computer…</button> '
            f'<span class="empty" data-said>{esc(f"Uploaded: {have}" if have else "")}</span></div>')


#: The page half. The board is on this machine, so it opens the dialog and hands back where it landed; a
#: cancel comes back empty and the field keeps what it had. Not a reload: this fills a field in and the rest
#: of the form stays put. The field itself is a way in too, and both are held while the dialog is open.
SCRIPT = """
document.addEventListener('click', async event => {
  const button = event.target.closest('[data-choose]');
  if (!button) return;
  const box = document.getElementById(button.dataset.choose);
  const doors = document.querySelectorAll(`[data-choose="${button.dataset.choose}"]`);
  doors.forEach(door => { door.disabled = true; });
  try {
    const answer = await fetch('/choose', {method:'POST', headers:{'Content-Type':'application/json'},
                                           body: JSON.stringify({start: box.value, field: box.id})});
    const picked = (await answer.text()).trim();
    if (picked) { box.value = picked; box.dispatchEvent(new Event('change', {bubbles: true})); }
  } finally { doors.forEach(door => { door.disabled = false; }); }
});
// On a hosted board (`hosted_folders.py`): a folder or a file of the person's own is sent up a piece at a
// time, as JSON, and the field is given where it landed; a repository is cloned from its address.
const PIECE = 1024 * 1024, MOST = 200, BYTES = 50 * 1024 * 1024;
const base64 = blob => new Promise((done, failed) => {
  const reader = new FileReader();
  reader.onload = () => done(String(reader.result).split(',')[1] || '');
  reader.onerror = failed;
  reader.readAsDataURL(blob);
});
// Not `fetch`: the board says every POST's answer at the foot of the window (`press_feedback.py`), and these
// answer with a path on a machine the person cannot see, two hundred times over. What is said is said here.
const hostedPost = (path, body) => new Promise((done, failed) => {
  const asked = new XMLHttpRequest();
  asked.open('POST', path + location.search);
  asked.setRequestHeader('Content-Type', 'application/json');
  asked.onload = () => done({ok: asked.status === 200, text: asked.responseText.trim()});
  asked.onerror = () => failed(new Error('the board did not answer'));
  asked.send(JSON.stringify(body));
});
document.addEventListener('change', async event => {
  const input = event.target.closest('input[data-upload]');
  if (!input || !input.files.length) return;
  const box = document.getElementById(input.dataset.upload);
  const said = input.closest('.hosted').querySelector('[data-said]');
  const one = input.hasAttribute('data-file');
  // A dotfile does not travel, so it is not counted either: the board would drop it.
  const files = [...input.files].map(file => ({file, path: one ? file.name
    : (file.webkitRelativePath || file.name).split('/').slice(1).join('/') || file.name}))
    .filter(each => !each.path.split('/').some(part => part.startsWith('.')));
  const bytes = files.reduce((sum, each) => sum + each.file.size, 0);
  if (files.length > MOST || bytes > BYTES) {
    said.textContent = `That is ${files.length} files and ${Math.ceil(bytes / 1048576)} MB. A brief carries at `
      + `most ${MOST} files and ${BYTES / 1048576} MB: choose the folder the brief is in, not one above it.`;
    return;
  }
  const id = [...crypto.getRandomValues(new Uint8Array(12))].map(n => n.toString(16).padStart(2, '0')).join('');
  input.disabled = true;
  let landed = '', sent = 0;
  try {
    for (const each of files) {
      for (let offset = 0; offset === 0 || offset < each.file.size; offset += PIECE) {
        const answer = await hostedPost('/upload', {id, path: each.path, offset, file: one,
          data: await base64(each.file.slice(offset, offset + PIECE))});
        if (!answer.ok) throw new Error(answer.text);
        landed = answer.text;
      }
      said.textContent = `Uploading: ${++sent} of ${files.length}`;
    }
    box.value = landed;
    said.textContent = one ? `Uploaded: ${files[0].file.name}` : `Uploaded: ${files.length} files`;
    box.dispatchEvent(new Event('change', {bubbles: true}));
  } catch (fault) { said.textContent = `Not uploaded: ${fault.message}`; }
  finally { input.disabled = false; }
});
document.addEventListener('click', event => {
  const button = event.target.closest('[data-pick]');
  if (button) document.querySelector(`input[data-upload="${button.dataset.pick}"]`).click();
});
document.addEventListener('click', async event => {
  const button = event.target.closest('[data-clone]');
  if (!button) return;
  const box = document.getElementById(button.dataset.clone);
  const address = document.getElementById(button.dataset.clone + '-address').value.trim();
  const said = button.closest('.hosted').querySelector('[data-said]');
  if (!address) return;
  button.disabled = true;
  said.textContent = 'Fetching…';
  try {
    const answer = await hostedPost('/clone', {url: address});
    if (!answer.ok) { said.textContent = answer.text; return; }
    box.value = answer.text;
    said.textContent = 'Fetched: ' + answer.text.split('/').pop();
    box.dispatchEvent(new Event('change', {bubbles: true}));
  } catch (fault) { said.textContent = `Not fetched: ${fault.message}`; }
  finally { button.disabled = false; }
});
"""

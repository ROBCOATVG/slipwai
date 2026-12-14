PATCH

**Try it starts a project that keeps nothing in Compose but its own apps.** A project on an embedded store
has no database and no sign-in server in `docker-compose.yml`, only its apps in the `app` profile. `docker
compose up` then says *no service selected* and fails, and Try it stopped at *starting the database and
sign-in*. That step is now skipped where the file has no service a plain `up` starts.

**Catch-up:** `slipwai upgrade`, then start Try it again.

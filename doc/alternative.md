---
seo_title: "protoprimer vs: uv, pyenv, mise, direnv - comparison"
---

```{eval-rst}
.. meta::
   :description: How protoprimer compares to uv, pyenv, mise, direnv, pdm, and hatch for bootstrapping an isolated Python environment in a repo clone.
   :keywords: protoprimer, alternative, comparison, uv, pyenv, mise, direnv, pdm, hatch
```

# Alternative

```{contents}
:local:
:depth: 2
```

## What is `protoprimer` **NOT** an alternative to?

`protoprimer` can work together with all these tools:

*   `python` providers:

    *   `uv`

    *   `pyenv`

    *   `conda`

    *   ...

*   dev-env managers:

    *   `mise`

    *   `direnv`

    *   ...

*   project managers:

    *   `uv`

    *   `pdm`

    *   `hatch`

    *   ...

*   build systems:

    *   `make`

    *   ...

**But** all of the above tools have to be **pre-installed**!

The question is:
> Who bootstraps the bootstrappers?

## "True" alternative: manual

<details>
<summary>For simple cases, a sample manual may work:</summary>

*   **Download** specific `python` version.

*   **Configure** to use that `python` version.

*   **Configure** private artifact repositories (if any).

*   **Create** `venv`:

    ```shell
    python -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    ```

*   **Run** custom post-`venv` bootstrap steps (if any):

    ```shell
    ./post_venv_bootstrap
    ```

*   **Ensure** the correct `venv` is activated to run:

    ```shell
    ./some_app
    ```

</details>

Have we missed any details?

What can possibly go wrong when doing it manually?

## Falling forward to `protoprimer`

Automating away any manual steps delights users.

Using `shell` is an obvious but limiting option:
> [Why not `shell`?][doc_background_why_not_shell]

Instead, `protoprimer`:

*   keeps the blast radius of changes contained within the repo clone
*   collapses the **stack** into one committed script
*   requires nothing but a **wild** `python` executable in `PATH`
*   bootstraps the **required** `python`
*   pins versions of **all** the tools
*   invokes custom steps in a reliable and isolated environment

[doc_background_why_not_shell]: background_why_not_shell.md

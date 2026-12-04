#!/usr/bin/env python
import errno
import json
import os
import shutil
import subprocess
from enum import Enum
from typing import List, Tuple

YES = "{{YES}}"
NO = "{{NO}}"
WEBAPP = "{{WEBAPP}}"
WEBAPP_VITE = "{{WEBAPP_VITE}}"
SPA = "{{SPA}}"
SPA_NEXT = "{{SPA_NEXT}}"
ALPINE = "{{ALPINE}}"
DEBIAN = "{{DEBIAN}}"


class EncryptionPrompt(Enum):
    ENCRYPTED = 1
    EXCLUDED = 2


def cleanup():
    cwd = os.getcwd()
    print('cleanup paths in %s' % cwd)

    cleanup_paths = []
    rename_paths: List[Tuple[str, str]] = []  # Tuples of old -> new path
    symlinks = []

    dockerfiles = [
        'Dockerfile-django',
        'Dockerfile-django.production',
        'Dockerfile-node',
        'Dockerfile-node.production',
        'Dockerfile-poetry',
    ]

    if '{{ cookiecutter.docker_base_image }}' == ALPINE:
        cleanup_paths += [
            f'{dockerfile}.debian'
            for dockerfile in dockerfiles
        ]
    elif '{{ cookiecutter.docker_base_image }}' == DEBIAN:
        rename_paths += [
            (f'{dockerfile}.debian', dockerfile)
            for dockerfile in dockerfiles
        ]

    if '{{ cookiecutter.include_celery}}' == NO:
        cleanup_paths += [
            '{{ cookiecutter.django_folder_name }}/{{ cookiecutter.default_django_app }}/celery.py',
            '{{ cookiecutter.django_folder_name }}/{{ cookiecutter.default_django_app }}/celery_settings.py',
            '{{ cookiecutter.django_folder_name }}/{{ cookiecutter.default_django_app }}/tasks.py',
        ]

    if '{{ cookiecutter.frontend_style }}' in [WEBAPP, WEBAPP_VITE]:
        cleanup_paths += [
            'app',
            'app-next',
            'Dockerfile-node.production',
            '{{ cookiecutter.django_folder_name }}/accounts/api_urls.py',
            '{{ cookiecutter.django_folder_name }}/accounts/jwt',
            '{{ cookiecutter.django_folder_name }}/accounts/rest',
            '{{ cookiecutter.django_folder_name }}/templates/emails/base.txt',
            '{{ cookiecutter.django_folder_name }}/templates/emails/password_reset.txt',
            '{{ cookiecutter.django_folder_name }}/{{ cookiecutter.default_django_app }}/rest/',
            '{{ cookiecutter.django_folder_name }}/static/502.html',
            '{{ cookiecutter.django_folder_name }}/static/robots.txt',
            'ansible/roles/deploy/templates/razzle.env',
            'ansible/roles/deploy/templates/nginx/conf.d/common.node.include',
            'ansible/roles/deploy/templates/nginx/conf.d/app.proxy_node.include',
            'deploy/nginx/app.{{cookiecutter.repo_name}}.proxy_node.include',
            'deploy/nginx/common.{{cookiecutter.repo_name}}.node.include',
        ]
        if '{{ cookiecutter.frontend_style }}' == WEBAPP_VITE:
            # Vite variant: webpack configs and the babel/jest stack are not used
            cleanup_paths += [
                'webapp/webapp/webpack',
                'webapp/.babelrc',
            ]
        else:
            # Webpack variant: the vite/vitest setup is not used
            cleanup_paths += [
                'webapp/vite.config.ts',
                'webapp/webapp/types/vitest.d.ts',
                'webapp/webapp/src/storybook.test.tsx',
            ]
    elif '{{ cookiecutter.frontend_style }}' in [SPA, SPA_NEXT]:
        cleanup_paths += [
            'webapp',
            '{{ cookiecutter.django_folder_name }}/accounts/emails.py',
            '{{ cookiecutter.django_folder_name }}/accounts/forms.py',
            '{{ cookiecutter.django_folder_name }}/accounts/urls.py',
            '{{ cookiecutter.django_folder_name }}/accounts/views.py',
            '{{ cookiecutter.django_folder_name }}/templates/accounts/',
            '{{ cookiecutter.django_folder_name }}/templates/base.html',
            '{{ cookiecutter.django_folder_name }}/templates/home.html',
            '{{ cookiecutter.django_folder_name }}/templates/registration/',
        ]

    if '{{ cookiecutter.frontend_style }}' in [WEBAPP, WEBAPP_VITE]:
        if '{{ cookiecutter.webapp_include_storybook }}' == NO:
            cleanup_paths += [
                'webapp/webapp/src/.storybook',
                'webapp/webapp/src/.storybook-vite',
                'webapp/webapp/src/storyshots.test.js',
                'webapp/webapp/src/storybook.test.tsx',
                'webapp/webapp/src/components/Counter/Counter.stories.tsx',
                'webapp/webapp/src/components/HelloWorld/HelloWorld.stories.tsx',
                'webapp/webapp/src/components/NavigationBar/NavigationBar.stories.tsx',
            ]
        elif '{{ cookiecutter.frontend_style }}' == WEBAPP_VITE:
            # Swap in the Storybook setup built on @storybook/react-vite.
            # Storyshots does not exist for Storybook 8, so the snapshot
            # test is webpack-only.
            rename_paths += [
                ('webapp/webapp/src/.storybook', 'webapp/webapp/src/.storybook-webpack'),
                ('webapp/webapp/src/.storybook-vite', 'webapp/webapp/src/.storybook'),
            ]
            cleanup_paths += [
                'webapp/webapp/src/.storybook-webpack',
                'webapp/webapp/src/storyshots.test.js',
            ]
        else:
            cleanup_paths += [
                'webapp/webapp/src/.storybook-vite',
            ]

    if '{{ cookiecutter.use_cypress }}' == NO:
        cleanup_paths += [
            '.env.cypress',
            'docker-compose.cypress.yml',
            'Makefile-cypress',
            'cypress/',
            '{{ cookiecutter.django_folder_name }}/cypress/',
            '{{ cookiecutter.django_folder_name }}/settings/test_cypress.py',
        ]
    else:
        if '{{ cookiecutter.frontend_style }}' in [SPA, SPA_NEXT]:
            # Order is important: rename first, then cleanup
            rename_paths += [
                ('cypress/cypress.json', 'app/cypress.json'),
                ('cypress/integration/spa.auth.spec.js', 'cypress/integration/auth.spec.js'),
                ('cypress/', 'app/cypress'),
            ]
            cleanup_paths += [
                'app/cypress/integration/webapp.auth.spec.js',  # operate on an already renamed path
            ]
        elif '{{ cookiecutter.frontend_style }}' in [WEBAPP, WEBAPP_VITE]:
            # Order is important: rename first, then cleanup
            rename_paths += [
                ('cypress/cypress.json', 'webapp/cypress.json'),
                ('cypress/integration/webapp.auth.spec.js', 'cypress/integration/auth.spec.js'),
                ('cypress/', 'webapp/cypress'),
            ]
            cleanup_paths += [
                'webapp/cypress/integration/spa.auth.spec.js',  # operate on an already renamed path
            ]

    if '{{ cookiecutter.thorgate }}' == NO:
        cleanup_paths += ['utils/terraform', 'tg-project.yaml']
    else:
        cleanup_paths += [
            'ansible/roles/deploy/tasks/nginx_shared.yml',
            'ansible/roles/deploy/tasks/files/nginx-shared',
        ]

    if '{{ cookiecutter.build_in_ci }}' == NO:
        cleanup_paths += [
            "ansible/roles/deploy/templates/registry.sh",
            "scripts/images",
        ]

    if '{{ cookiecutter.use_mypy }}' == NO:
        cleanup_paths += [
            '{{cookiecutter.repo_name}}/mypy.ini',
        ]

    if '{{ cookiecutter.use_auto_deploy }}' == NO:
        cleanup_paths += [
            "ansible/roles/autodeploy",
            "ansible/ansible-ci.cfg",
            "ansible/autodeploy.yml",
            "ansible/autodeploy.adoc",
            "scripts/deploy",
        ]

    if '{{ cookiecutter.use_kubernetes }}' == NO:
        # Remove the Helm/Argo scaffold when the project isn't k8s-deployed.
        # See CookiecutterVariables.adoc#use_kubernetes for what this gates.
        cleanup_paths += [
            "helm_deploy",
        ]
    elif '{{ cookiecutter.frontend_style }}' in [WEBAPP, WEBAPP_VITE]:
        # No separate node app to configure, so no node secrets to seal.
        cleanup_paths += [
            "helm_deploy/dev/secrets/node-env.yaml",
        ]

    if os.getenv("DPT_CI_PROJECT_TEST") != "1":
        remove_ci_project_generation_extra_commands(cwd)

    # remove CC leftovers
    kill_lines(cwd)

    # Rename SPA folder to be correct one
    if '{{ cookiecutter.frontend_style }}' == SPA_NEXT:
        print('Switching SPA app to app-next')
        app_dir = os.path.join(cwd, "app")
        app_next_dir = os.path.join(cwd, "app-next")
        shutil.rmtree(app_dir)
        os.rename(app_next_dir, app_dir)
    elif '{{ cookiecutter.frontend_style }}' == SPA:
        cleanup_paths += ["app-next"]

    if '{{ cookiecutter.frontend_style }}' != SPA_NEXT:
        cleanup_paths += [
            'AGENTS.md',
            'CLAUDE.md',
            'docs/agent-guides',
        ]

    # Rename first, then cleanup
    for old_path, new_path in rename_paths:
        old_full_path = os.path.join(cwd, old_path)
        new_full_path = os.path.join(cwd, new_path)

        os.rename(old_full_path, new_full_path)

    for path in cleanup_paths:
        full_path = os.path.join(cwd, path)

        if not os.path.exists(full_path):
            res = 'NO FILE'
        else:
            if os.path.isdir(full_path):
                fn = shutil.rmtree
            else:
                fn = os.remove

            try:
                fn(full_path)
                res = 'OK'

            except OSError as e:
                if e.errno == errno.EACCES:
                    res = 'ACCESS DENIED'

                else:
                    raise

        print('Removing %s: %s' % (path, res))

    for src, dst in symlinks:
        os.symlink(src, dst)

    if (
        '{{ cookiecutter.frontend_style }}' in [WEBAPP, WEBAPP_VITE]
        and '{{ cookiecutter.webapp_typescript }}' == NO
    ):
        strip_typescript(cwd)

    run_lint_fix(cwd)


def run_npx(args, cwd):
    """Run an npx command, falling back to the project's node Docker image.

    Used by the TypeScript stripping step, which needs a node toolchain that
    may not be available on the host.
    """
    if shutil.which('npx') is not None:
        try:
            subprocess.check_call(
                ['npx', '--version'],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        except (subprocess.CalledProcessError, OSError):
            pass  # broken npx shim, fall back to Docker
        else:
            return subprocess.check_call(['npx', '--yes'] + args, cwd=cwd)

    if shutil.which('docker') is not None:
        return subprocess.check_call([
            'docker', 'run', '--rm',
            '-u', f'{os.getuid()}:{os.getgid()}',
            '-e', 'HOME=/tmp',
            '-v', f'{cwd}:/work',
            '-w', '/work',
            'node:{{ cookiecutter.node_version }}-alpine',
            'npx', '--yes',
        ] + args)

    raise SystemExit(
        'webapp_typescript=no requires either Node.js (npx) or Docker on the host '
        'to strip the type information from the webapp sources.'
    )


def strip_typescript(cwd):
    """Convert the TypeScript webapp sources to plain JS (webapp_typescript=no).

    Uses detype (https://github.com/cyco130/detype), which removes type
    annotations but keeps formatting and comments intact.
    """
    print('Stripping TypeScript type information from webapp sources')

    webapp_dir = os.path.join(cwd, 'webapp')

    # Tooling that only makes sense with TypeScript
    for path in [
        os.path.join(webapp_dir, 'tsconfig.json'),
        os.path.join(webapp_dir, 'typed-scss-modules.config.ts'),
        os.path.join(webapp_dir, 'webapp', 'types'),
    ]:
        if os.path.isdir(path):
            shutil.rmtree(path)
        elif os.path.exists(path):
            os.remove(path)

    src_dir = os.path.join(webapp_dir, 'webapp', 'src')
    detyped_dir = src_dir + '.detyped'

    # Drop declaration files (e.g. *.module.scss.d.ts) before converting
    for root, _dirs, files in os.walk(src_dir):
        for name in files:
            if name.endswith('.d.ts'):
                os.remove(os.path.join(root, name))

    # detype formats its output with prettier, which resolves the "prettier" key
    # in package.json. The @thorgate/prettier-config preset is not installed yet
    # at this point, so temporarily inline its options.
    pkg_path = os.path.join(webapp_dir, 'package.json')
    with open(pkg_path) as fp:
        original_pkg = fp.read()

    pkg = json.loads(original_pkg)
    # The stripped output is all plain JS, which the project formats with
    # trailingComma=all (see the preset's *.js override)
    pkg['prettier'] = {
        'trailingComma': 'all',
        'printWidth': 80,
        'singleQuote': True,
        'jsxSingleQuote': False,
        'endOfLine': 'lf',
        'tabWidth': 4,
        'semi': True,
        'overrides': [
            {'files': '*.js', 'options': {'trailingComma': 'all'}},
            {'files': '*.jsx', 'options': {'trailingComma': 'all'}},
        ],
    }
    with open(pkg_path, 'w') as fp:
        json.dump(pkg, fp, indent=2)

    # Babel (used by detype under the hood) would similarly try to load the
    # presets from .babelrc, which are not installed yet either.
    babelrc_path = os.path.join(webapp_dir, '.babelrc')
    babelrc_backup = babelrc_path + '.pre-detype'
    if os.path.exists(babelrc_path):
        os.rename(babelrc_path, babelrc_backup)

    try:
        # Directory mode converts .ts/.tsx to .js/.jsx; other files (scss,
        # plain js, ...) are not copied over, so merge them in afterwards.
        # Hidden directories (e.g. .storybook) are skipped entirely by the
        # directory mode, so their .ts/.tsx files are converted one by one.
        run_npx(['detype@2', 'webapp/src', 'webapp/src.detyped'], webapp_dir)
        for root, _dirs, files in os.walk(src_dir):
            rel = os.path.relpath(root, src_dir)
            for name in files:
                src_file = os.path.join(root, name)
                if name.endswith(('.ts', '.tsx')):
                    stripped_name = (
                        name[:-4] + '.jsx' if name.endswith('.tsx') else name[:-3] + '.js'
                    )
                    if os.path.exists(os.path.join(detyped_dir, rel, stripped_name)):
                        continue
                    os.makedirs(os.path.join(detyped_dir, rel), exist_ok=True)
                    run_npx(
                        [
                            'detype@2',
                            os.path.relpath(src_file, webapp_dir),
                            os.path.relpath(
                                os.path.join(detyped_dir, rel, stripped_name), webapp_dir
                            ),
                        ],
                        webapp_dir,
                    )
                    continue
                dst_dir = os.path.join(detyped_dir, rel)
                os.makedirs(dst_dir, exist_ok=True)
                shutil.copy2(src_file, os.path.join(dst_dir, name))
        shutil.rmtree(src_dir)
        os.rename(detyped_dir, src_dir)

        vite_config = os.path.join(webapp_dir, 'vite.config.ts')
        if os.path.exists(vite_config):
            run_npx(['detype@2', 'vite.config.ts', 'vite.config.js'], webapp_dir)
            os.remove(vite_config)
    finally:
        with open(pkg_path, 'w') as fp:
            fp.write(original_pkg)
        if os.path.exists(babelrc_backup):
            os.rename(babelrc_backup, babelrc_path)


def kill_lines(path):
    """
    Will run sed on all files in path and remove leftovers from commented out cookie cutter code ` # - ` or ` // - `
    """
    re = '^\s*(#|//) -\s*$'
    for escape in "()/|":
        re = re.replace(escape, fr"\{escape}")
    sed_command = f"/{re}/d"
    print(f"removing kill lines | {sed_command} | @ { path }")
    return subprocess.check_call(["find", path, "-type", "f", "-exec", "sed", "-i", sed_command, "{}", "+"])


def remove_ci_project_generation_extra_commands(path):
    """
    Will line containing CI_TEST_PROJECT_GENERATE and the following it.
    """

    sed_command = f"/CI_TEST_PROJECT_GENERATE/,+1d"
    return subprocess.check_call(["find", path, "-type", "f", "-exec", "sed", "-i", sed_command, "{}", "+"])


def run_lint_fix(path):
    try:
        env = {**os.environ, "RUFF_CACHE_DIR": ".ruff_cache"}
        subprocess.check_output(["ruff", "check", "--fix", path], env=env)
        subprocess.check_output(["ruff", "format", path], env=env)
    except subprocess.CalledProcessError as e:
        print("ERROR: %s" % e.output.decode())
        raise e


def ask_input(prompt, default_response=None, allowed_responses=None):
    while True:
        result = input(prompt)

        if allowed_responses is None:
            if result:
                return result.lower()

        if result.lower() in allowed_responses:
            return result.lower()

        if not result and default_response:
            return default_response.lower()


def ansible_vault_encrypt():
    ansible_vault_file = "host_vars/{{ cookiecutter.test_host }}/vault.yml"

    with open(os.path.join('ansible', ansible_vault_file)) as fp:
        if "ANSIBLE_VAULT" in fp.read():
            return EncryptionPrompt.ENCRYPTED

    # Disable vault encryption and any prompts
    # This means that default action of not committing vault file will be applied
    is_disabled = os.getenv("DISABLE_PROJECT_TEMPLATE_VAULT_ENCRYPT")
    if is_disabled and is_disabled == '1':
        return EncryptionPrompt.EXCLUDED

    has_ansible_support = False
    if shutil.which('ansible-vault') is not None:
        has_ansible_support = True

    if has_ansible_support:
        should_encrypt = ask_input(
            "Encrypt ansible vault for {{ cookiecutter.test_host }}? [Y/n] ",
            default_response="y",
            allowed_responses=["y", "n"]
        )

        if should_encrypt == "y":
            cwd = os.getcwd()
            subprocess.check_call(
                ['ansible-vault', 'encrypt', ansible_vault_file],
                cwd=os.path.join(cwd, 'ansible'),
            )
            print("Vault files are encrypted")
            return EncryptionPrompt.ENCRYPTED

    print("Vault files are not added to VCS")
    return EncryptionPrompt.EXCLUDED


def is_git_repository(path):
    return path.startswith('/') and os.path.exists(path) and os.path.exists(os.path.join(path, '.git'))


def get_local_commit(template_dir='{{ cookiecutter._template }}'):
    return subprocess.check_output(["git", "rev-parse", "@"], cwd=template_dir).decode().strip()


def get_commit_details(commit_id, template_dir='{{ cookiecutter._template }}'):
    sep = ':|:|:'

    return subprocess.check_output([
        "git",
        "--no-pager",
        "log",
        "-n",
        "1",
        "--oneline",
        "--format=%H{0}%an <%ae>{0}%cI{0}%s".format(sep),
        commit_id,
    ], cwd=template_dir).decode().strip().split(':|:|:')


def get_local_branch(template_dir='{{ cookiecutter._template }}'):
    return subprocess.check_output(["git", "rev-parse", "--abbrev-ref", "@"], cwd=template_dir).decode().strip()


def create_repos():
    if subprocess.check_call(['git', '--version']) != 0:
        # This is unlikely, but just in case, display some sensible message.
        print("No git executable found on path. Skipping Git setup")
        return

    if os.path.exists('.git'):
        print('Creating git repository - SKIP - already exists')
        return

    ansible_vault_encryption = ansible_vault_encrypt()

    template_dir = '{{ cookiecutter._template }}'

    initial_commit_message = 'Initial commit\n\nCreated from django-project-template'
    if is_git_repository(template_dir):
        commit_id = get_local_commit(template_dir)
        initial_commit_message = '{} `{} {}`'.format(
            initial_commit_message,
            get_local_branch(),
            ' '.join(get_commit_details(commit_id)),
        )

    print('Creating git repository')
    subprocess.check_call(['git', 'init'])
    subprocess.check_call(['git', 'checkout', '-b', 'template'])
    subprocess.check_call(['git', 'add', '.'])

    if ansible_vault_encryption == EncryptionPrompt.EXCLUDED:
        ansible_vault_file = "ansible/host_vars/{{ cookiecutter.test_host }}/vault.yml"
        subprocess.check_call(['git', 'rm', '--cached', ansible_vault_file])

    subprocess.check_call(['git', 'commit', '-m', initial_commit_message])
    subprocess.check_call(['git', 'checkout', '-b', 'master'])

    print('Git repository initialized. First commit is in branch `template`.')
    print('Create a repository in Gitlab (https://gitlab.com/projects/new).')
    print('Look for the repository address and run:')
    print('    git remote add origin <repository_address>')
    print('    git push -u origin master')
    print('    git checkout template')
    print('    git push -u origin template')


def main():
    """Do some stuff based on configuration"""

    cleanup()
    create_repos()


if __name__ == '__main__':
    main()

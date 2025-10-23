import os
import subprocess
from pathlib import Path


from django.core.management.base import BaseCommand
from django.conf import settings


class Command(BaseCommand):
    help = ''

    def add_arguments(self, parser):
        parent_dir = settings.BASE_DIR.absolute().parent
        theme_dir = parent_dir / 'themes'
        try:
            theme_list = os.listdir(theme_dir)
            theme_paths = [theme_dir / theme for theme in theme_list]
            theme_list = [t.stem for t in theme_paths if t.is_dir()]
            theme_list.sort()
            self.theme_list = theme_list
            self.theme_dir = theme_dir
        except:
            self.theme_list = []
            self.theme_dir = None
        parser.add_argument(
            '--theme',
            dest='theme',
            type=str,
            required=False,
            choices=self.theme_list
        )
        parser.add_argument(
            '--missing',
            dest='missing',
            action='store_true'
        )
        parser.add_argument(
            '--make-all',
            dest='make_all',
            action='store_true'
        )

    def handle(self, *args, **options):
        theme = options.get('theme', None)
        missing = options.get('missing', False)
        make_all = options.get('make_all', False)
        targets = []
        css_dir = settings.BASE_DIR / 'frontend/static/css'
        if not (make_all or missing):
            if not theme:
                self.stderr.write(f'ERROR: Missing required arguments. Must provide theme name to "--theme" or pass "--missing"/"--make-all"')
                return False
            targets.append(theme)
            css_files = os.listdir(css_dir)
            css_files = [css.replace('.min.css', '') for css in css_files]
            if theme in css_files:
                existing = 1
        else:
            existing = 0
            if missing:
                targets = self.theme_list.copy()
                css_files = os.listdir(css_dir)
                css_files = [css.replace('.min.css', '') for css in css_files]
                for css in css_files:
                    if css in targets:
                        targets.remove(css)
                        existing += 1
            else:
                targets = self.theme_list.copy()
                existing = len(os.listdir(css_dir))
        self.stdout.write(
            f'INFO: Running SASS processor on {len(targets)} target themes. Detected {existing} existing CSS files already in destination folder.'
        )
        targets = [
            self.theme_dir / target
            for target in targets
        ]
        targets = [target for target in targets if target.is_dir()]
        failures = 0
        finished = []
        for idx, target in enumerate(targets):
            operation = idx + 1
            self.stdout.write(f'\nTarget #{operation}')
            scss_path = target / 'theme.scss'
            if not scss_path.exists():
                self.stderr.write(
                    f'ERROR: Cannot locate "theme.scss" file for target "{target.stem}". Skipping'
                )
                failures += 1
                continue
            outfile = f'{target.stem}.min.css'
            out_path = css_dir / outfile
            command = f'sass --no-source-map --style=compressed {scss_path.as_posix()} {out_path.as_posix()}'
            try:
                subprocess.call(
                    command,
                    shell=True,
                    stderr=subprocess.STDOUT,
                    cwd=Path('.').absolute().parent
                )
            except Exception as err:
                self.stderr.write(f'ERROR: Encountered following error for target "{target.stem}": {err}\nSkipping.')
                failures += 1
                continue
            finished.append(target)
        self.stdout.write(f'SUCCESS: Finished all operations. {len(finished)} themes generated, encountered {failures} failures.')
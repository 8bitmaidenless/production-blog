import os
from pathlib import Path
from random import choice

from django.conf import settings
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = ''

    def add_arguments(self, parser):
        theme_path = settings.BASE_DIR / 'frontend/static/css/'
        try:
            themes = os.listdir(theme_path)
            themes = [f for f in themes if f.endswith('.css')]
            themes = [t.replace('.min.css', '') for t in themes]
            themes.sort()
            self.theme_list = themes
        except:
            self.theme_list = []
        parser.add_argument(
            '--theme',
            dest='theme',
            type=str,
            required=False,
            choices=self.theme_list
        )
        parser.add_argument(
            '--random',
            dest='is_random',
            action='store_true'
        )

    def handle(self, *args, **options):
        is_random = options.get('is_random', False)
        all_themes = self.theme_list.copy()
        theme_env = settings.BULMA_ENV_PATH
        theme_env = Path(theme_env)
        if theme_env.exists():
            with open(theme_env, 'r') as file:
                current = file.read().strip().lower()
        else:
            current = 'none'
        theme = options.get('theme', None)
        if is_random or theme is None:
            if current in all_themes:
                all_themes.remove(current)
            theme = choice(all_themes)
        if not theme:
            self.stderr.write(
                f'ERROR: Could not parse a valid theme name based on the provided args.'
            )
            return False
        theme = theme.lower()
        all_themes.append(current)
        if theme not in all_themes:
            self.stderr.write(
                f'ERROR: Could not locate theme "{theme}". Ensure your desired theme exists as a .css file in the /static/css folder.'
            )
            return False
        with open(theme_env, 'w') as file:
            file.write(theme)
        self.stdout.write(f'SUCCESS: The project is now configured to use the "{theme}" theme with Bulma CSS. Refresh your browser to see these changes reflect in your project.')
        
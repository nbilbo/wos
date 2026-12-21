# local.
from app.languages import en_US
from app.languages import es_ES
from app.languages import pt_BR


class Language(object):
    """Manages application translations and language selection.

    Attributes:
        languages: Dictionary containing the available language translations.
        language: Dictionary containing the currently selected translations.
    """
    def __init__(self, language: str = 'en_US') -> None:
        """Initializes the language manager.

        Args:
            language: Language identifier to load. Defaults to 'en_US'.
                Falls back to English if the requested language is unavailable.
        """
        self.languages = {'en_US': en_US.LANGUAGE, 'pt_BR': pt_BR.LANGUAGE, 'es_ES': es_ES.LANGUAGE}
        self.language = self.languages.get(language, self.languages['en_US'])

    def get(self, key: str) -> str:
        """Retrieves the translation associated with a key.

        Args:
            key: Translation identifier.

        Returns:
            Translated string if the key exists, or the original key
            if no translation is available.
        """
        return self.language.get(key, key)

    def set_language(self, language: str) -> None:
        """Changes the currently selected application language.

        Args:
            language: Language identifier to select. Falls back to
                English if the requested language is unavailable.
        """
        self.language = self.languages.get(language, self.languages['en_US'])


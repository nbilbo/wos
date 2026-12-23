class Settings(object):
    def __init__(self) -> None:
        
        # ru-topaz
        # self.sniff_filter = 'tcp port 15403'
        # self.server_port = 15403

        # br-tourmaline
        self.server_port = 15103
        self.sniff_filter = f'tcp port {self.server_port}'

        # self.dark_theme = 'darkly'
        # self.light_theme = 'cosmo'
        # self.language = 'pt_BR'
        # self.language = 'es_ES'
        self.formatted_time = '%H:%M:%S %d/%m/%Y'
        self.dark_theme = 'gruvbox-dark'
        self.light_theme = 'gruvbox-light'
        self.theme = 'gruvbox-dark'
        self.font_size = 14
        self.language = 'en_US'


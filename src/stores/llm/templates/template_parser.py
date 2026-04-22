import os 


class TemplateParser:

    def __init__(self, language: str = None, default_language= 'en'):

        self.current_path = os.path.dirname(os.path.abspath(__file__))
        self.defult_language = default_language
        self.language = None 

        self.set_language(language)

    def set_language(self, language: str):
        
        language_path = os.path.join(self.current_path, "locales", language)
        if language and os.path.exists(language_path):
            self.language = language
        else:
            self.language = self.defult_language

    def get(self, group: str, key: str, vars: dict = {}):

        if not group or not key:
            return None
        group_path = os.path.join(self.current_path, "locales", self.language, f"{group}.py")
        if not os.path.exists(group_path):
            group_path = os.path.join(self.current_path, "locales", self.defult_language, f"{group}.py")

        if not os.path.exists(group_path):
            return None
        
        # import group module
        module = __import__(f"stores.llm.templates.locales.{self.language}.{group}", fromlist=[group])

        if not module:
            return None
        
        key_attribute = getattr(module, key)
        return key_attribute.substitute(vars)

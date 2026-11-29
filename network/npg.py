class NPGManager:
    def __init__(self, npg_definitions):
        self.npg_definitions = npg_definitions

    def get_npg(self, npg_number):
        for npg in self.npg_definitions:
            if npg["npg"] == npg_number:
                return npg

        return None

    def get_messages(self, npg_number):
        npg = self.get_npg(npg_number)

        if npg is None:
            return []

        return npg.get("associated_messages", [])
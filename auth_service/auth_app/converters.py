class FloatConverter:
    regex = r"\d+\.\d+|\d+"  # Regex to match a float or an integer

    def to_python(self, value):
        return float(value)

    def to_url(self, value):
        return str(value)

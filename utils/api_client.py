import requests


class ApiClient:
    """
    Thin wrapper around 'requests', same purpose as BasePage for the UI:
    tests call readable methods (get_products, verify_login) instead of
    building raw requests.get(url, params=...) calls inline. If the API
    base URL or auth mechanism changes, we fix it here once.
    """

    def __init__(self, base_url: str):
        self.base_url = base_url

    def get(self, endpoint: str, params: dict = None):
        response = requests.get(f"{self.base_url}{endpoint}", params=params)
        return response

    def post(self, endpoint: str, data: dict = None):
        response = requests.post(f"{self.base_url}{endpoint}", data=data)
        return response
from typing import Any

from myne.core.errors import UpstreamServiceError
from myne.core.http import HttpClient
from myne.domain.market import is_excluded_merchant, merchant_url
from myne.domain.models import Money
from myne.domain.money import money_from
from myne.integrations.types import LensMatch


class SerpApiClient:
    """SerpApi engines used by MYNE: image upload and Google Lens."""

    _BASE_URL = "https://serpapi.com"
    _SERVICE = "serpapi"
    _NO_RESULTS_MARKER = "hasn't returned any results"

    def __init__(
        self,
        http: HttpClient,
        api_key: str,
        *,
        country: str,
        language: str,
        default_currency: str,
    ) -> None:
        self._http = http
        self._api_key = api_key
        self._country = country
        self._language = language
        self._currency = default_currency

    async def upload_image(self, data: bytes, mime_type: str) -> str:
        """Returns an `image_id` valid for ~10 minutes. SerpApi caps uploads at 500 KB."""
        payload = await self._http.request_json(
            self._SERVICE,
            "POST",
            f"{self._BASE_URL}/image",
            data={"api_key": self._api_key},
            files={"image": ("bag.jpg", data, mime_type)},
        )
        if not isinstance(payload, dict) or payload.get("error"):
            error = payload.get("error") if isinstance(payload, dict) else "malformed response"
            raise UpstreamServiceError(self._SERVICE, f"image upload failed: {error}")
        image_id = payload.get("image_id")
        if not isinstance(image_id, str) or not image_id:
            raise UpstreamServiceError(self._SERVICE, "image upload returned no image_id")
        return image_id

    async def google_lens(
        self,
        *,
        image_id: str | None = None,
        image_url: str | None = None,
        query: str | None = None,
    ) -> list[LensMatch]:
        if (image_id is None) == (image_url is None):
            raise ValueError("Provide exactly one of image_id or image_url")
        params: dict[str, Any] = {"type": "all", "hl": self._language, "country": self._country}
        params.update({"image_id": image_id} if image_id else {"url": image_url})
        if query:
            params["q"] = query
        payload = await self._search("google_lens", params)
        matches: list[LensMatch] = []
        for item in payload.get("visual_matches", []):
            url = merchant_url(item.get("link"))
            if not item.get("title") or is_excluded_merchant(seller=item.get("source"), url=url):
                continue
            matches.append(
                LensMatch(
                    title=item["title"],
                    url=url,
                    source=item.get("source"),
                    thumbnail_url=item.get("thumbnail"),
                    price=self._lens_price(item.get("price")),
                )
            )
        return matches

    def _lens_price(self, price: dict[str, Any] | None) -> Money | None:
        if not price:
            return None
        return money_from(
            price.get("value"), price.get("extracted_value"), default_currency=self._currency
        )

    async def _search(self, engine: str, params: dict[str, Any]) -> dict[str, Any]:
        payload = await self._http.request_json(
            self._SERVICE,
            "GET",
            f"{self._BASE_URL}/search.json",
            params={**params, "engine": engine, "api_key": self._api_key},
        )
        if not isinstance(payload, dict):
            raise UpstreamServiceError(self._SERVICE, f"{engine}: malformed response")
        error = payload.get("error")
        if error and self._NO_RESULTS_MARKER not in str(error):
            raise UpstreamServiceError(self._SERVICE, f"{engine}: {error}")
        return payload

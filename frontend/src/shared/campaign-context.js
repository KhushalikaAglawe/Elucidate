const KEY = "elucidate_active_campaign";

export function getCampaignId() {

  const params = new URLSearchParams(location.search);

  if (params.get("new") === "1") return null;

  if (params.has("campaign_id")) return params.get("campaign_id");
  return localStorage.getItem(KEY);
}

export function setCampaignId(id) {

  if (id) {
    localStorage.setItem(KEY, id);
  } else {
    localStorage.removeItem(KEY);
  }
}

export function campaignURL(page, id) {

  const path = "/" + page.replace(/^[./]+/, "");

  return id
    ? `${path}?campaign_id=${encodeURIComponent(id)}`
    : path;
}

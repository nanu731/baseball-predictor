// Exercise the real server contract with a synthetic MLB response.
exports.replyWithSchedule = async (route, payload) => {
  const {createHandler} = await import('./worker.mjs');
  const handler = createHandler({assets:{}, fetcher:async () => Response.json(payload)});
  const response = await handler(new Request(route.request().url()));
  return route.fulfill({status:response.status, contentType:'application/json', body:await response.text()});
};

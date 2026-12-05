import {createHandler} from './worker.mjs';

const schedule = createHandler({assets:{}});
export default {
  fetch(request) {
    if (new URL(request.url).pathname === '/api/schedule') return schedule(request);
    return new Response('Page not found', {status:404});
  }
};

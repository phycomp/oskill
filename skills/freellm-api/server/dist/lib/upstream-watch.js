import { AsyncLocalStorage } from 'node:async_hooks';
const store = new AsyncLocalStorage();
export function runWithUpstreamWatch(watch, fn) {
    return store.run(watch, fn);
}
export function currentUpstreamWatch() {
    return store.getStore();
}
//# sourceMappingURL=upstream-watch.js.map
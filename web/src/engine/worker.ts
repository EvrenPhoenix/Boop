/// <reference lib="webworker" />
import { createHost } from './host';
import type { HostRequest } from './types';

const scope = self as unknown as DedicatedWorkerGlobalScope;
const host = createHost((e) => scope.postMessage(e));
scope.onmessage = (e: MessageEvent<HostRequest>) => host.handle(e.data);

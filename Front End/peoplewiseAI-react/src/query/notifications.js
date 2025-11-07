// src/query/notifications.js
import api from './client.js';

export async function subscribeNotification(payload) {
    const res = await api.post('/api/v1/notifications/subscribe', payload);
    return res.data;
}

export async function listSubscriptions(params = {}) {
    const res = await api.get('/api/v1/notifications/subscriptions', { params });
    return res.data;
}

export async function updateSubscription(subscription_id, payload) {
    const res = await api.patch(`/api/v1/notifications/subscriptions/${subscription_id}`, payload);
    return res.data;
}

export async function deleteSubscription(subscription_id) {
    const res = await api.delete(`/api/v1/notifications/subscriptions/${subscription_id}`);
    return res.data;
}

export async function testNotification(payload = {}) {
    const res = await api.post('/api/v1/notifications/test', payload);
    return res.data;
}

export async function listEvents(params = {}) {
    const res = await api.get('/api/v1/notifications/events', { params });
    return res.data;
}

export async function listDeliveries(params = {}) {
    const res = await api.get('/api/v1/notifications/deliveries', { params });
    return res.data;
}

export default {
    subscribeNotification,
    listSubscriptions,
    updateSubscription,
    deleteSubscription,
    testNotification,
    listEvents,
    listDeliveries,
};


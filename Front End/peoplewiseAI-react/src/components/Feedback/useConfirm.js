import React, { useCallback, useRef, useState } from "react";
import ConfirmDialog from "./ConfirmDialog.jsx";

function useConfirm() {
    const resolverRef = useRef(null);
    const [state, setState] = useState({
        open: false,
        title: "Are you sure?",
        message: "This action cannot be undone.",
        confirmText: "Confirm",
        cancelText: "Cancel",
        danger: true,
    });
    const [busy, setBusy] = useState(false);

    const confirm = useCallback((opts = {}) => {
        return new Promise((resolve) => {
            resolverRef.current = resolve;
            setState((s) => ({ ...s, ...opts, open: true }));
        });
    }, []);

    const handleCancel = useCallback(() => {
        setBusy(false);
        setState((s) => ({ ...s, open: false }));
        resolverRef.current?.(false);
        resolverRef.current = null;
    }, []);

    const handleConfirm = useCallback(async () => {
        setBusy(true);
        setBusy(false);
        setState((s) => ({ ...s, open: false }));
        resolverRef.current?.(true);
        resolverRef.current = null;
    }, []);

    const Confirm = useCallback(
        () =>
            React.createElement(ConfirmDialog, {
                open: state.open,
                title: state.title,
                message: state.message,
                confirmText: state.confirmText,
                cancelText: state.cancelText,
                danger: state.danger,
                busy,
                onCancel: handleCancel,
                onConfirm: handleConfirm,
            }),
        [state, busy, handleCancel, handleConfirm]
    );

    return { confirm, Confirm };
}

export default useConfirm;   // default export
export { useConfirm };       // named export too

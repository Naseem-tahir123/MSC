"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";
import {
  Alert,
  Button,
  Card,
  ConfirmDialog,
  FormField,
  Input,
  StatusBadge,
  useToast,
} from "@/components/ui";
import { ApiError, apiFetch } from "@/lib/api/client";
import type { Me } from "@/lib/auth/types";
import { ME_QUERY_KEY, useMe } from "@/lib/auth/use-me";
import { applyApiErrors } from "@/lib/forms";
import { t } from "@/lib/i18n";

type Setup = { otpauth_url: string; secret: string; qr_svg: string };

const codeSchema = z.object({
  code: z.string().trim().min(6, { error: t("auth.validation.code") }).max(32),
});
type CodeValues = z.infer<typeof codeSchema>;

/** Group a base32 secret in fours so it is easier to type. */
function groupSecret(secret: string) {
  return secret.match(/.{1,4}/g)?.join(" ") ?? secret;
}

export function TwoFactorSettings() {
  const { data: me } = useMe();
  const queryClient = useQueryClient();
  const toast = useToast();
  const [setup, setSetup] = useState<Setup>();
  const [recoveryCodes, setRecoveryCodes] = useState<string[]>();
  const [disableOpen, setDisableOpen] = useState(false);
  const [formError, setFormError] = useState<string>();

  const refreshMe = (otpEnabled?: boolean) => {
    // Update the badge at once, then confirm against the server.
    if (otpEnabled !== undefined) {
      queryClient.setQueryData<Me>(ME_QUERY_KEY, (old) =>
        old ? { ...old, otp_enabled: otpEnabled } : old,
      );
    }
    return queryClient.invalidateQueries({ queryKey: ME_QUERY_KEY });
  };

  const confirmForm = useForm<CodeValues>({ resolver: zodResolver(codeSchema) });
  const disableForm = useForm<CodeValues>({ resolver: zodResolver(codeSchema) });

  const start = useMutation({
    mutationFn: () => apiFetch<Setup>("/me/2fa/setup", { method: "POST" }),
    onSuccess: (data) => {
      setFormError(undefined);
      setSetup(data);
      confirmForm.reset();
    },
    onError: (error) => setFormError(applyApiErrors(error, confirmForm.setError, [])),
  });

  const confirm = useMutation({
    mutationFn: (values: CodeValues) =>
      apiFetch<{ recovery_codes: string[] }>("/me/2fa/confirm", { json: values }),
    onSuccess: (data) => {
      setSetup(undefined);
      setRecoveryCodes(data.recovery_codes);
      refreshMe(true);
    },
    onError: (error) => {
      if (error instanceof ApiError && error.status === 409) {
        setSetup(undefined);
        refreshMe();
      }
      setFormError(applyApiErrors(error, confirmForm.setError, ["code"]));
    },
  });

  const disable = useMutation({
    mutationFn: (values: CodeValues) => apiFetch<void>("/me/2fa/disable", { json: values }),
    onSuccess: () => {
      setDisableOpen(false);
      disableForm.reset();
      refreshMe(false);
      toast(t("security.disabledToast"), "success");
    },
    onError: (error) => {
      const message = applyApiErrors(error, disableForm.setError, ["code"]);
      if (message) disableForm.setError("code", { type: "server", message });
    },
  });

  if (!me) return null;
  const enabled = me.otp_enabled;

  return (
    <Card
      title={t("security.twoFactorTitle")}
      actions={
        <StatusBadge tone={enabled ? "success" : "neutral"}>
          {enabled ? t("security.on") : t("security.off")}
        </StatusBadge>
      }
    >
      <div className="flex flex-col gap-4">
        <p className="text-neutral-600">{t("security.twoFactorBody")}</p>
        {formError && <Alert tone="danger">{formError}</Alert>}

        {recoveryCodes && (
          <div className="flex flex-col gap-3">
            <Alert tone="warning" title={t("security.recoveryTitle")}>
              {t("security.recoveryBody")}
            </Alert>
            <ul className="grid grid-cols-2 gap-2 rounded-lg bg-neutral-50 p-4 font-mono text-base">
              {recoveryCodes.map((code) => (
                <li key={code}>{code}</li>
              ))}
            </ul>
            <div className="flex flex-col gap-2 sm:flex-row">
              <Button
                variant="secondary"
                onClick={async () => {
                  try {
                    await navigator.clipboard.writeText(recoveryCodes.join("\n"));
                    toast(t("security.copied"), "success");
                  } catch {
                    toast(t("common.genericError"), "danger");
                  }
                }}
              >
                {t("security.copyCodes")}
              </Button>
              <Button
                onClick={() => {
                  setRecoveryCodes(undefined);
                  toast(t("security.enabledToast"), "success");
                }}
              >
                {t("security.done")}
              </Button>
            </div>
          </div>
        )}

        {!enabled && !setup && !recoveryCodes && (
          <Button onClick={() => start.mutate()} loading={start.isPending}>
            {t("security.enable")}
          </Button>
        )}

        {!enabled && setup && (
          <div className="flex flex-col gap-4">
            <h3 className="font-semibold">{t("security.scanTitle")}</h3>
            <p className="text-sm text-neutral-600">{t("security.scanBody")}</p>
            {/* eslint-disable-next-line @next/next/no-img-element -- inline SVG data URI */}
            <img
              src={setup.qr_svg}
              alt={t("security.qrAlt")}
              width={200}
              height={200}
              className="size-50 self-center rounded-lg border border-neutral-200 bg-white p-2"
            />
            <p className="text-sm text-neutral-600">
              {t("security.manualEntry")}{" "}
              <code className="font-mono text-base break-all text-neutral-900">
                {groupSecret(setup.secret)}
              </code>
            </p>
            <form
              noValidate
              onSubmit={confirmForm.handleSubmit((values) => {
                setFormError(undefined);
                confirm.mutate(values);
              })}
              className="flex flex-col gap-4"
            >
              <h3 className="font-semibold">{t("security.confirmTitle")}</h3>
              <FormField
                label={t("auth.fields.code")}
                error={confirmForm.formState.errors.code?.message}
              >
                <Input
                  inputMode="numeric"
                  autoComplete="one-time-code"
                  {...confirmForm.register("code")}
                />
              </FormField>
              <Button type="submit" loading={confirm.isPending} full>
                {t("security.confirmSubmit")}
              </Button>
            </form>
          </div>
        )}

        {enabled && !recoveryCodes && (
          <Button variant="secondary" onClick={() => setDisableOpen(true)}>
            {t("security.disable")}
          </Button>
        )}
      </div>

      <ConfirmDialog
        open={disableOpen}
        danger
        title={t("security.disableTitle")}
        description={t("security.disableBody")}
        confirmLabel={t("security.disableConfirm")}
        loading={disable.isPending}
        onCancel={() => {
          setDisableOpen(false);
          disableForm.reset();
        }}
        onConfirm={disableForm.handleSubmit((values) => disable.mutate(values))}
      >
        <FormField label={t("auth.fields.code")} error={disableForm.formState.errors.code?.message}>
          <Input autoComplete="one-time-code" {...disableForm.register("code")} />
        </FormField>
      </ConfirmDialog>
    </Card>
  );
}

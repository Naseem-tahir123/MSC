// English UI strings (NFR-12). Add a sibling catalogue (e.g. ur.ts) for Urdu.
export const en = {
  common: {
    appName: "Mashabrum Student Community",
    appShortName: "MSC",
    loading: "Loading…",
    close: "Close",
    cancel: "Cancel",
    confirm: "Confirm",
    tryAgain: "Try again",
    genericError: "Something went wrong. Please try again.",
    networkError: "We could not reach the server. Check your connection and try again.",
    skipToContent: "Skip to content",
  },
  nav: {
    main: "Main",
    home: "Home",
    dues: "Dues",
    events: "Events",
    more: "More",
    login: "Log in",
    register: "Register",
    logout: "Log out",
    accountSecurity: "Account security",
  },
  footer: {
    rights: "© {year} Mashabrum Student Community",
  },
  member: {
    homeTitle: "Welcome",
    homeComingSoon: "Your dues, events and announcements will appear here.",
    moreTitle: "More",
  },
  status: {
    success: "Success",
    warning: "Warning",
    danger: "Error",
    info: "Info",
    neutral: "Note",
  },
} as const;

export type Messages = typeof en;

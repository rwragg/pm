import { render, screen, within, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { KanbanBoard } from "@/components/KanbanBoard";
import { initialData } from "@/lib/kanban";

const fetchMock = vi.fn();

const mockBoardOk = () => ({
  ok: true,
  status: 200,
  json: async () => initialData,
});

describe("KanbanBoard", () => {
  beforeEach(() => {
    fetchMock.mockReset();
    vi.stubGlobal("fetch", fetchMock);
    fetchMock.mockImplementation(async (input: RequestInfo, init?: RequestInit) => {
      const url = String(input);
      if (url.includes("/api/board") && (!init?.method || init.method === "GET")) {
        return mockBoardOk();
      }
      if (url.includes("/api/board") && init?.method === "PUT") {
        const body = JSON.parse(String(init.body));
        return { ok: true, status: 200, json: async () => body };
      }
      return { ok: false, status: 404, json: async () => ({}) };
    });
  });

  it("renders five columns", async () => {
    render(<KanbanBoard />);
    await waitFor(() => {
      expect(screen.getAllByTestId(/column-/i)).toHaveLength(5);
    });
  });

  it("renames a column", async () => {
    render(<KanbanBoard />);
    const column = await waitFor(() => screen.getAllByTestId(/column-/i)[0]);
    const input = within(column).getByLabelText("Column title");
    await userEvent.clear(input);
    await userEvent.type(input, "New Name");
    expect(input).toHaveValue("New Name");
  });

  it("adds and removes a card", async () => {
    render(<KanbanBoard />);
    const column = await waitFor(() => screen.getAllByTestId(/column-/i)[0]);
    const addButton = within(column).getByRole("button", {
      name: /add a card/i,
    });
    await userEvent.click(addButton);

    const titleInput = within(column).getByPlaceholderText(/card title/i);
    await userEvent.type(titleInput, "New card");
    const detailsInput = within(column).getByPlaceholderText(/details/i);
    await userEvent.type(detailsInput, "Notes");

    await userEvent.click(within(column).getByRole("button", { name: /add card/i }));

    expect(within(column).getByText("New card")).toBeInTheDocument();

    const editButton = within(column).getByRole("button", {
      name: /edit new card/i,
    });
    await userEvent.click(editButton);
    const editTitle = within(column).getByLabelText("Card title");
    await userEvent.clear(editTitle);
    await userEvent.type(editTitle, "Edited card");
    await userEvent.click(within(column).getByRole("button", { name: /^save$/i }));
    expect(within(column).getByText("Edited card")).toBeInTheDocument();

    const deleteButton = within(column).getByRole("button", {
      name: /delete edited card/i,
    });
    await userEvent.click(deleteButton);

    expect(within(column).queryByText("Edited card")).not.toBeInTheDocument();
  });
});

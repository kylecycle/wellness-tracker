interface Props {
  value: string;
  onChange: (text: string) => void;
  onBlur: () => void;
  disabled?: boolean;
}

export function JournalInput({ value, onChange, onBlur, disabled }: Props) {
  return (
    <textarea
      value={value}
      onChange={(e) => onChange(e.target.value)}
      onBlur={onBlur}
      disabled={disabled}
      rows={3}
      placeholder="Write something about your day..."
      className="w-full border border-gray-300 dark:border-gray-600 rounded-lg p-3 text-sm focus:outline-none focus:ring-2 focus:ring-gray-300 resize-none dark:bg-gray-700 dark:text-gray-100 dark:placeholder-gray-500"
    />
  );
}

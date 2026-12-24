beforeEach(() => resetState());
test('lưu', async () => { await page.getByRole('button', {name: 'Lưu'}).click(); expect(await page.getByText('Đã lưu')).toBeVisible(); });

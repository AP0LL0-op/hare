function y = nanmean(x)
y = mean(x(~isnan(x)));
end
